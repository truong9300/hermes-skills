"""Step 4 — give every segment a real start/end, and write the SRT.

This is the step that removes all manual syncing.

We already know the exact words (we wrote the script), so we never trust the
transcriber's spelling. We transcribe only to obtain a *timeline*, then match
our own tokens against the recognised ones with a sequence matcher. Mistakes
in the ASR output become gaps, and gaps get interpolated.

Result: every image duration and every subtitle cue is derived, never typed.
"""
from __future__ import annotations

import difflib

from .common import (Project, die, info, media_duration, norm_token, srt_time,
                     step)

MAX_CUE_WORDS = 9
MAX_CUE_SECONDS = 4.0


# --------------------------------------------------------------------------
def _transcribe(project: Project) -> list[dict]:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        die("pip install faster-whisper")

    acfg = project.cfg["align"]
    info(f'loading whisper "{acfg["model"]}" on {acfg["device"]}…')
    model = WhisperModel(acfg["model"], device=acfg["device"],
                         compute_type=acfg["compute_type"])
    segs, _ = model.transcribe(
        str(project.voice),
        language=acfg["language"],
        word_timestamps=True,
        vad_filter=False,
        beam_size=5,
    )
    words: list[dict] = []
    for s in segs:
        for w in (s.words or []):
            n = norm_token(w.word)
            if n:
                words.append({"n": n, "start": float(w.start),
                              "end": float(w.end)})
    return words


# --------------------------------------------------------------------------
def _script_tokens(segments: list[dict]) -> list[dict]:
    """Flat token list carrying surface form + owning segment."""
    toks: list[dict] = []
    for seg in segments:
        for surface in seg["text"].split():
            n = norm_token(surface)
            if not n:
                continue
            toks.append({"s": surface, "n": n, "seg": seg["idx"]})
    return toks


def _map_times(script: list[dict], asr: list[dict], total: float) -> None:
    """Attach start/end to every script token, interpolating unmatched ones."""
    sm = difflib.SequenceMatcher(
        None, [t["n"] for t in script], [w["n"] for w in asr], autojunk=False)
    for i, j, size in sm.get_matching_blocks():
        for k in range(size):
            script[i + k]["start"] = asr[j + k]["start"]
            script[i + k]["end"] = asr[j + k]["end"]

    matched = [i for i, t in enumerate(script) if "start" in t]
    if not matched:
        die("Alignment failed: no overlap between script and transcript. "
            "Check that voice.wav really is this script.")
    coverage = len(matched) / len(script)
    info(f"matched {coverage:.0%} of script tokens")
    if coverage < 0.6:
        info("WARNING low coverage — timings will be rough")

    # edges
    first, last = matched[0], matched[-1]
    for i in range(first):
        f = (i + 1) / (first + 1)
        script[i]["start"] = script[first]["start"] * f
        script[i]["end"] = script[first]["start"] * ((i + 2) / (first + 2))
    for i in range(last + 1, len(script)):
        f = (i - last) / (len(script) - last)
        script[i]["start"] = script[last]["end"] + (total - script[last]["end"]) * f
        script[i]["end"] = script[i]["start"]

    # interior gaps
    for a, b in zip(matched, matched[1:]):
        if b - a <= 1:
            continue
        t0, t1 = script[a]["end"], script[b]["start"]
        span = max(t1 - t0, 0.0)
        n = b - a
        for k in range(1, n):
            script[a + k]["start"] = t0 + span * (k - 1) / n
            script[a + k]["end"] = t0 + span * k / n


# --------------------------------------------------------------------------
def _write_srt(project: Project, script: list[dict]) -> int:
    cues: list[list[dict]] = []
    buf: list[dict] = []
    for tok in script:
        buf.append(tok)
        long_enough = buf[-1]["end"] - buf[0]["start"] >= MAX_CUE_SECONDS
        ends_clause = tok["s"][-1] in ".!?,;:—"
        if len(buf) >= MAX_CUE_WORDS or long_enough or (
                ends_clause and len(buf) >= 4):
            cues.append(buf)
            buf = []
    if buf:
        cues.append(buf)

    lines: list[str] = []
    for i, cue in enumerate(cues, start=1):
        start = cue[0]["start"]
        end = max(cue[-1]["end"], start + 0.4)
        lines += [str(i), f"{srt_time(start)} --> {srt_time(end)}",
                  " ".join(t["s"] for t in cue), ""]
    project.out_dir.mkdir(parents=True, exist_ok=True)
    project.srt.write_text("\n".join(lines), encoding="utf-8")
    return len(cues)


# --------------------------------------------------------------------------
def build(project: Project) -> dict:
    step("STEP 4 — align script to audio")
    m = project.load()
    if not project.voice.exists():
        die("No voice.wav — run `voice` first.")

    total = media_duration(project.voice)
    asr = _transcribe(project)
    info(f"{len(asr)} words recognised in {total:.1f}s")

    script = _script_tokens(m["segments"])
    _map_times(script, asr, total)

    # segment boundaries = midpoint between neighbouring words, so the images
    # butt up against each other with no gap and no overlap.
    by_seg: dict[int, list[dict]] = {}
    for t in script:
        by_seg.setdefault(t["seg"], []).append(t)

    order = [s["idx"] for s in m["segments"]]
    bounds: list[float] = [0.0]
    for a, b in zip(order, order[1:]):
        left = by_seg[a][-1]["end"]
        right = by_seg[b][0]["start"]
        bounds.append(max(left, min(right, (left + right) / 2)))
    bounds.append(total)

    for seg, start, end in zip(m["segments"], bounds, bounds[1:]):
        seg["start"] = round(max(0.0, start), 3)
        seg["end"] = round(max(start + 0.5, end), 3)
        seg["duration"] = round(seg["end"] - seg["start"], 3)

    n_cues = _write_srt(project, script)
    m["words"] = [{"w": t["s"], "s": round(t["start"], 3),
                   "e": round(t["end"], 3), "seg": t["seg"]} for t in script]
    durs = [s["duration"] for s in m["segments"]]
    m["stats"].update({
        "voice_seconds": round(total, 2),
        "shortest_shot": round(min(durs), 2),
        "longest_shot": round(max(durs), 2),
        "srt_cues": n_cues,
    })
    project.save(m)

    info(f"shots run {min(durs):.1f}s – {max(durs):.1f}s")
    info(f"subtitles → {project.srt} ({n_cues} cues)")
    if max(durs) > 20:
        info("NOTE a shot over 20s will feel static — consider splitting it")
    return m
