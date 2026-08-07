#!/usr/bin/env python3
"""vox-story — image-narration video pipeline.

    python run.py segment              cut script.txt into shots
    python run.py prompts              write an image prompt per shot
    python run.py voice                render the narration
    python run.py align                derive timings + subtitles
    python run.py images               generate every image in parallel
    python run.py render               build the final mp4
    python run.py review               audit pacing/hook/prompts (free, instant)
    python run.py cutout --src a.jpg   isolate an object as a transparent PNG
    python run.py karaoke              word-by-word subtitles (out/subs.ass)
    python run.py all                  everything, in order
    python run.py status               where the project stands

Common flags:
    --slug NAME        work on projects/NAME (default: config.json)
    --force            redo a step that is already done
    --only 3,17,42     images: regenerate just these shots
"""
from __future__ import annotations

import argparse
import sys

from pipeline import (align, cutout, images, karaoke, prompts, render,
                      review, segment, voice)
from pipeline.common import Project, info, load_config, step


def cmd_status(project: Project) -> None:
    step(f"project: {project.slug}")
    if not project.manifest.exists():
        info("nothing yet — run `segment`")
        return
    m = project.load()
    segs = m["segments"]
    n = len(segs)
    have_prompt = sum(1 for s in segs if s.get("prompt"))
    have_img = sum(1 for s in segs if s.get("image"))
    have_time = sum(1 for s in segs if s.get("duration") is not None)
    clips = len(list(project.clips_dir.glob("clip_*.mp4")))

    rows = [
        ("segments", f"{n}"),
        ("prompts", f"{have_prompt}/{n}"),
        ("voiceover", "yes" if project.voice.exists() else "no"),
        ("timings", f"{have_time}/{n}"),
        ("subtitles", "yes" if project.srt.exists() else "no"),
        ("images", f"{have_img}/{n}"),
        ("clips", f"{clips}/{n}"),
        ("final", "yes" if project.final.exists() else "no"),
    ]
    for k, v in rows:
        print(f"  {k:<12} {v}")
    if m.get("stats"):
        print()
        for k, v in m["stats"].items():
            print(f"  {k:<16} {v}")
    missing = [s["idx"] for s in segs if not s.get("image")]
    if missing:
        print(f"\n  missing images: {missing}")


def main() -> None:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("command", choices=[
        "segment", "prompts", "voice", "align", "images", "render",
        "review", "cutout", "karaoke", "all", "status"])
    ap.add_argument("--slug")
    ap.add_argument("--config")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", help="comma-separated segment indices")
    ap.add_argument("--src", help="cutout: source image, relative to the project")
    ap.add_argument("--out", help="cutout: destination png")
    ap.add_argument("--method", default="rembg",
                    choices=["rembg", "chroma", "grabcut"])
    ap.add_argument("--bbox", help="grabcut: x0,y0,x1,y1")
    args = ap.parse_args()

    cfg = load_config(args.config)
    project = Project(cfg, args.slug)
    project.ensure_dirs()
    only = ([int(x) for x in args.only.split(",")] if args.only else None)

    c = args.command
    if c == "status":
        cmd_status(project)
    elif c == "segment":
        segment.build(project)
    elif c == "prompts":
        prompts.build(project, force=args.force)
    elif c == "voice":
        voice.build(project, force=args.force)
    elif c == "align":
        align.build(project)
    elif c == "images":
        images.build(project, only=only)
    elif c == "render":
        render.build(project)
    elif c == "review":
        review.build(project)
    elif c == "karaoke":
        karaoke.build(project)
    elif c == "cutout":
        if not args.src:
            raise SystemExit("cutout needs --src (path inside the project)")
        src = project.dir / args.src
        dst = (project.dir / args.out) if args.out else (
            project.dir / "cutouts" / (src.stem + ".png"))
        bbox = [int(x) for x in args.bbox.split(",")] if args.bbox else None
        cutout.cut(src, dst, args.method, bbox)
    elif c == "all":
        segment.build(project)
        prompts.build(project)
        voice.build(project)
        align.build(project)
        karaoke.build(project)
        review.build(project)
        images.build(project)
        render.build(project)
        print("\n  Done. Review the video before uploading.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\ninterrupted — rerun the same command to resume", file=sys.stderr)
        sys.exit(130)
