#!/usr/bin/env python3
"""Chạy pipeline vox-story cho 1 slug — thay thế `run.py` (đã xoá khỏi VPS).

Cách dùng (trên VPS /root/vox-story):
    python3.11 run_pipeline.py <slug> [--force]

Bước: segment → voice (edge-tts, KHÔNG ElevenLabs) → align → karaoke.
Render riêng (nặng, chạy background) — xem cuối file.
Yêu cầu: projects/<slug>/script.txt + images/source_XX.jpg đã upload,
config.json trong project có slug đúng.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/root/vox-story")
sys.path.insert(0, str(ROOT))

from pipeline.common import load_config, Project  # noqa: E402
from pipeline.segment import build as seg_build  # noqa: E402
from pipeline.align import build as align_build  # noqa: E402
from pipeline.karaoke import build as karaoke_build  # noqa: E402

def media_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    return float(out)

def setup_manifest(p: Project, duration: float) -> None:
    """Timing theo voice thực + gán image source_XX cho mọi segment."""
    m = p.load()
    total_w = sum(s["words"] for s in m["segments"])
    wps = total_w / duration
    cur = 0.0
    for s in m["segments"]:
        dur = s["words"] / wps
        s["start"] = round(cur, 3)
        s["end"] = round(cur + dur, 3)
        s["duration"] = round(dur, 3)
        cur += dur
    for s in m["segments"]:
        s["image"] = f"source_{s['idx']:02d}.jpg"
        if "chart" in s:
            s["chart"] = None
    p.save(m)
    print(f"Manifest OK: {len(m['segments'])} segments, {cur:.1f}s")

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3.11 run_pipeline.py <slug> [--force]")
        sys.exit(1)
    slug = sys.argv[1]
    force = "--force" in sys.argv

    cfg_path = ROOT / "projects" / slug / "config.json"
    p = Project(load_config(str(cfg_path)))

    # 1. Segment
    m = seg_build(p)
    print(f"Segment OK: {len(m['segments'])} segments")

    # 2. Voice — edge-tts (ElevenLabs chưa config trên VPS)
    p.ensure_dirs()
    if p.voice.exists() and not force:
        print(f"voice.wav đã có ({media_duration(p.voice):.1f}s) — bỏ qua")
    else:
        subprocess.run([
            "edge-tts", "--voice", "vi-VN-NamMinhNeural", "--rate=-5%",
            "--file", str(p.script), "--write-media", str(p.voice),
        ], check=True)
        print(f"Voice OK: {media_duration(p.voice):.1f}s")

    # 3. Manifest timing theo voice thực
    setup_manifest(p, media_duration(p.voice))

    # 4. Align + karaoke (cần faster-whisper hệ thống)
    align_build(p)
    karaoke_build(p)
    (p.dir / "out" / "subs.srt").unlink(missing_ok=True)  # BẮT BUỘC xoá SRT cũ
    print("Align + Karaoke OK → sẵn sàng render")

if __name__ == "__main__":
    main()

# ============ RENDER (chạy riêng, background, VPS 1 core chậm) ============
# python3.11 -c "
# import sys; sys.path.insert(0, '/root/vox-story')
# from pipeline.common import load_config, Project
# from pipeline.render import build as render_b
# p = Project(load_config('/root/vox-story/projects/<slug>/config.json'))
# render_b(p)
# "
# Trước render: rm -f projects/<slug>/clips/*.mp4 projects/<slug>/out/final.mp4
