"""Optional step — audit the video from the manifest alone.

Everything here is free and instant, because it reads structure rather than
pixels: shot pacing, hook length, sentence rhythm, prompt repetition, subtitle
reading speed. It catches the failures that are cheap to fix *before* you
spend money on images.

What it cannot tell you: whether anyone stayed. Only YouTube Analytics knows
that. Treat the score as a pre-flight checklist, not a prediction.
"""
from __future__ import annotations

import re
import statistics as st
from pathlib import Path

from .common import Project, info, step

# Thresholds. Chosen for 8-12 minute narration videos; loosen them for
# sleep/long-form, where a slow shot is the point.
HOOK_SECONDS = 15.0
HOOK_MAX_WORDS = 42
SHOT_TOO_LONG = 18.0
SHOT_TOO_SHORT = 4.0
CPS_TOO_FAST = 20.0
JACCARD_DUPLICATE = 0.62
CHAPTER_HOG = 0.40


class Finding:
    def __init__(self, area: str, level: str, msg: str,
                 segments: list[int] | None = None):
        self.area = area
        self.level = level          # ok | warn | bad
        self.msg = msg
        self.segments = segments or []

    @property
    def icon(self) -> str:
        return {"ok": "ok  ", "warn": "warn", "bad": "BAD "}[self.level]

    def line(self) -> str:
        tail = f"  → shots {self.segments}" if self.segments else ""
        return f"  [{self.icon}] {self.area:<16} {self.msg}{tail}"


def _dur(seg: dict) -> float:
    d = seg.get("duration")
    return float(d) if d is not None else float(seg.get("est_seconds") or 0)


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def _words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+", text.lower())


# --------------------------------------------------------------------------
def _check_hook(segs: list[dict]) -> list[Finding]:
    out: list[Finding] = []
    used, words = 0.0, 0
    for seg in segs:
        d = _dur(seg)
        if used + d > HOOK_SECONDS:
            share = max(0.0, HOOK_SECONDS - used) / d if d else 0
            words += int(len(_words(seg["text"])) * share)
            break
        used += d
        words += len(_words(seg["text"]))

    if words == 0:
        return [Finding("hook", "warn", "no timings yet — run `align` first")]
    if words > HOOK_MAX_WORDS:
        out.append(Finding("hook", "bad",
                           f"{words} words in the first {HOOK_SECONDS:.0f}s — "
                           f"cut to under {HOOK_MAX_WORDS}"))
    else:
        out.append(Finding("hook", "ok", f"{words} words in the opening"))

    first = _sentences(segs[0]["text"])
    if first and len(_words(first[0])) > 20:
        out.append(Finding("hook", "warn",
                           f"opening sentence is {len(_words(first[0]))} words "
                           "— front-load the concrete image"))
    return out


def _check_pacing(segs: list[dict]) -> list[Finding]:
    durs = [_dur(s) for s in segs]
    if not any(durs):
        return [Finding("pacing", "warn", "no durations available")]
    out: list[Finding] = []

    long_ = [s["idx"] for s in segs if _dur(s) > SHOT_TOO_LONG]
    short = [s["idx"] for s in segs if 0 < _dur(s) < SHOT_TOO_SHORT]
    if long_:
        out.append(Finding("pacing", "bad",
                           f"{len(long_)} shot(s) hold past {SHOT_TOO_LONG:.0f}s",
                           long_[:12]))
    if short:
        out.append(Finding("pacing", "warn",
                           f"{len(short)} shot(s) under {SHOT_TOO_SHORT:.0f}s "
                           "will read as a flash", short[:12]))

    mean = st.mean(durs)
    spread = st.pstdev(durs)
    if spread < 1.2 and len(durs) > 6:
        out.append(Finding("pacing", "warn",
                           f"shots are near-identical in length "
                           f"({mean:.1f}s ±{spread:.1f}) — metronomic"))
    else:
        out.append(Finding("pacing", "ok",
                           f"{len(durs)} shots, mean {mean:.1f}s ±{spread:.1f}"))
    return out


def _check_rhythm(segs: list[dict]) -> list[Finding]:
    by_ch: dict[int, list[int]] = {}
    for seg in segs:
        for sent in _sentences(seg["text"]):
            by_ch.setdefault(seg.get("chapter", 1), []).append(len(_words(sent)))
    if not by_ch:
        return []
    out: list[Finding] = []
    means = {c: st.mean(v) for c, v in by_ch.items() if v}
    overall = st.mean([w for v in by_ch.values() for w in v])
    if overall > 22:
        out.append(Finding("rhythm", "warn",
                           f"average sentence is {overall:.0f} words — "
                           "narration will feel dense"))
    else:
        out.append(Finding("rhythm", "ok",
                           f"average sentence {overall:.0f} words"))
    keys = sorted(means)
    if len(keys) >= 2 and means[keys[-1]] > means[keys[0]] * 1.4:
        out.append(Finding("rhythm", "warn",
                           f"sentences grow from {means[keys[0]]:.0f} to "
                           f"{means[keys[-1]]:.0f} words — the ending drags"))
    return out


def _check_chapters(segs: list[dict]) -> list[Finding]:
    tot: dict[int, float] = {}
    for seg in segs:
        tot[seg.get("chapter", 1)] = tot.get(seg.get("chapter", 1), 0) + _dur(seg)
    total = sum(tot.values())
    if total <= 0 or len(tot) < 2:
        return []
    hog = max(tot, key=lambda k: tot[k])
    share = tot[hog] / total
    if share > CHAPTER_HOG:
        return [Finding("structure", "warn",
                        f"chapter {hog} is {share:.0%} of the runtime — "
                        "split it so there is a turn in the middle")]
    return [Finding("structure", "ok", f"{len(tot)} chapters, balanced")]


def _check_prompts(m: dict) -> list[Finding]:
    suffix = set(_words(m.get("style_suffix") or ""))
    segs = [s for s in m["segments"]
            if s.get("prompt") and not s.get("chart")
            and not s.get("composite")]
    if not segs:
        return [Finding("visuals", "warn", "no prompts yet — run `prompts`")]

    sets = {s["idx"]: set(_words(s["prompt"])) - suffix for s in segs}
    dupes: list[tuple[int, int, float]] = []
    idxs = sorted(sets)
    for i, a in enumerate(idxs):
        for b in idxs[i + 1:]:
            inter = len(sets[a] & sets[b])
            union = len(sets[a] | sets[b]) or 1
            j = inter / union
            if j >= JACCARD_DUPLICATE:
                dupes.append((a, b, j))

    out: list[Finding] = []
    if dupes:
        dupes.sort(key=lambda t: -t[2])
        pairs = ", ".join(f"{a}~{b}" for a, b, _ in dupes[:6])
        out.append(Finding("visuals", "bad" if len(dupes) > 3 else "warn",
                           f"{len(dupes)} near-identical prompt pair(s): {pairs}"))
    else:
        out.append(Finding("visuals", "ok", "no repeated compositions"))

    lengths = [len(_words(s["prompt"])) - len(suffix) for s in segs]
    thin = [s["idx"] for s, L in zip(segs, lengths) if L < 18]
    if thin:
        out.append(Finding("visuals", "warn",
                           f"{len(thin)} prompt(s) are too thin to be specific",
                           thin[:12]))

    banned = re.compile(r"\b(logo|trademark|text reading|sign saying|caption)\b", re.I)
    risky = [s["idx"] for s in segs if banned.search(s["prompt"])]
    if risky:
        out.append(Finding("visuals", "bad",
                           "prompt asks for readable text or branding", risky[:12]))
    return out


def _check_subs(project: Project) -> list[Finding]:
    if not project.srt.exists():
        return [Finding("subtitles", "warn", "no subs.srt yet — run `align`")]
    raw = project.srt.read_text(encoding="utf-8").strip().split("\n\n")
    fast = 0
    total = 0
    for block in raw:
        lines = block.splitlines()
        if len(lines) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)",
                     lines[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        text = " ".join(lines[2:])
        dur = max(end - start, 0.01)
        total += 1
        if len(text) / dur > CPS_TOO_FAST:
            fast += 1
    if not total:
        return [Finding("subtitles", "warn", "subs.srt looks empty")]
    if fast / total > 0.15:
        return [Finding("subtitles", "warn",
                        f"{fast}/{total} cues exceed {CPS_TOO_FAST:.0f} "
                        "chars/sec — hard to read")]
    return [Finding("subtitles", "ok", f"{total} cues, readable pace")]


def _check_moves(segs: list[dict]) -> list[Finding]:
    moves = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
    same = [segs[i]["idx"] for i in range(1, len(segs))
            if moves[(segs[i]["idx"] - 1) % 4] == moves[(segs[i - 1]["idx"] - 1) % 4]]
    if same:
        return [Finding("motion", "warn",
                        "consecutive shots share a camera move", same[:12])]
    return [Finding("motion", "ok", "camera moves alternate")]


# --------------------------------------------------------------------------
def build(project: Project) -> dict:
    step("REVIEW — audit before you spend on images")
    m = project.load()
    segs = m["segments"]

    findings: list[Finding] = []
    findings += _check_hook(segs)
    findings += _check_pacing(segs)
    findings += _check_rhythm(segs)
    findings += _check_chapters(segs)
    findings += _check_prompts(m)
    findings += _check_subs(project)
    findings += _check_moves(segs)

    bad = sum(1 for f in findings if f.level == "bad")
    warn = sum(1 for f in findings if f.level == "warn")
    score = max(0, 100 - bad * 18 - warn * 7)

    for f in findings:
        print(f.line())

    total = sum(_dur(s) for s in segs)
    print()
    info(f"runtime ~{total / 60:.1f} min · {len(segs)} shots")
    info(f"{bad} blocking · {warn} worth a look · score {score}/100")
    if bad:
        info("fix the BAD lines before running `images` — they cost money")

    # markdown copy
    project.out_dir.mkdir(parents=True, exist_ok=True)
    md = ["# Review — " + project.slug, "",
          f"Runtime ~{total / 60:.1f} min · {len(segs)} shots · score {score}/100",
          "", "| | Area | Note | Shots |", "|---|---|---|---|"]
    for f in findings:
        md.append(f'| {f.level} | {f.area} | {f.msg} | '
                  f'{", ".join(map(str, f.segments)) or "—"} |')
    md += ["", "Structural checks only. Retention comes from YouTube Analytics."]
    out = project.out_dir / "review.md"
    out.write_text("\n".join(md), encoding="utf-8")
    info(f"written → {out}")

    m["stats"]["review_score"] = score
    project.save(m)
    return m
