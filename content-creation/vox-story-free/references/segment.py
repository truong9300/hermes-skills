"""Step 1 — cut script.txt into shot-sized segments and build manifest.json.

Segment boundaries are always sentence boundaries: never cut mid-sentence,
because the voiceover pause is what makes an image change feel intentional.

Chapters: separate them in script.txt with a line containing only `---`.
"""
from __future__ import annotations

import random

from .common import Project, info, split_sentences, step


def build(project: Project) -> dict:
    step("STEP 1 — segment script")
    if not project.script.exists():
        project.ensure_dirs()
        project.script.write_text(
            "Paste your English script here.\n\n"
            "---\n\n"
            "Use a line with three dashes to start a new chapter.\n",
            encoding="utf-8",
        )
        info(f"Created a blank script at {project.script} — fill it and rerun.")
        raise SystemExit(0)

    cfg = project.cfg["segment"]
    wps: float = cfg["words_per_second"]
    target_w = cfg["target_seconds"] * wps
    max_w = cfg["max_seconds"] * wps
    min_w = cfg["min_seconds"] * wps

    raw = project.script.read_text(encoding="utf-8")
    chapters = [c.strip() for c in raw.split("\n---\n")]
    chapters = [c for c in chapters if c]

    segments: list[dict] = []
    rng = random.Random(20260727)

    for ch_i, chapter in enumerate(chapters, start=1):
        buf: list[str] = []
        buf_w = 0

        def flush() -> None:
            nonlocal buf, buf_w
            if not buf:
                return
            text = " ".join(buf)
            segments.append({
                "idx": len(segments) + 1,
                "chapter": ch_i,
                "text": text,
                "words": len(text.split()),
                "est_seconds": round(len(text.split()) / wps, 2),
                "prompt": None,
                "seed": rng.randint(1, 2_000_000_000),
                "image": None,
                "clip": None,
                "start": None,
                "end": None,
            })
            buf, buf_w = [], 0

        for sent in split_sentences(chapter):
            w = len(sent.split())
            # A single monster sentence gets its own segment.
            if w >= max_w:
                flush()
                buf, buf_w = [sent], w
                flush()
                continue
            if buf_w + w > max_w:
                flush()
            buf.append(sent)
            buf_w += w
            if buf_w >= target_w:
                flush()
        flush()

    # Merge any runt segment into its neighbour so no image flashes by.
    merged: list[dict] = []
    for seg in segments:
        if merged and seg["words"] < min_w and merged[-1]["chapter"] == seg["chapter"]:
            prev = merged[-1]
            prev["text"] = f'{prev["text"]} {seg["text"]}'
            prev["words"] = len(prev["text"].split())
            prev["est_seconds"] = round(prev["words"] / wps, 2)
        else:
            merged.append(seg)
    for i, seg in enumerate(merged, start=1):
        seg["idx"] = i

    total_words = sum(s["words"] for s in merged)
    manifest = {
        "slug": project.slug,
        "style_suffix": project.cfg["prompts"]["style_suffix"],
        "style_bible": None,
        "segments": merged,
        "words": [],
        "stats": {
            "segments": len(merged),
            "words": total_words,
            "est_minutes": round(total_words / wps / 60, 2),
        },
    }
    project.save(manifest)

    info(f"{len(merged)} segments · {total_words} words · "
         f"~{manifest['stats']['est_minutes']} min estimated")
    info(f"manifest → {project.manifest}")
    return manifest
