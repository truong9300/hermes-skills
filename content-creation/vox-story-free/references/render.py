"""Step 6 — render the video.

Each image becomes its own short clip with a Ken Burns move, rendered in
parallel. Then the clips are concatenated without re-encoding, and only the
final pass touches audio and subtitles.

Rendering per clip rather than as one giant filter_complex means a crash costs
you one shot, not the whole video, and a re-render of shot 34 is instant.
"""
from __future__ import annotations

import concurrent.futures as cf
import os
from pathlib import Path

from .common import Project, die, info, need_binary, run, step

MOVES = ("zoom_in", "pan_right", "zoom_out", "pan_left")


def _zoompan(move: str, frames: int, amount: float,
             w: int, h: int, fps: int) -> str:
    z_max = 1.0 + amount
    if move == "zoom_in":
        z = f"1.0+{amount}*on/{frames}"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif move == "zoom_out":
        z = f"{z_max}-{amount}*on/{frames}"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif move == "pan_right":
        z = f"{z_max}"
        x, y = f"(iw-iw/zoom)*on/{frames}", "(ih-ih/zoom)/2"
    else:  # pan_left
        z = f"{z_max}"
        x, y = f"(iw-iw/zoom)*(1-on/{frames})", "(ih-ih/zoom)/2"
    return (f"zoompan=z='{z}':x='{x}':y='{y}'"
            f":d={frames}:s={w}x{h}:fps={fps}")


def _clip(seg: dict, project: Project) -> str | None:
    pcfg = project.cfg["project"]
    rcfg = project.cfg["render"]
    fps, w, h = pcfg["fps"], pcfg["width"], pcfg["height"]

    src = project.images_dir / seg["image"]
    dst = project.clips_dir / f'clip_{seg["idx"]:04d}.mp4'
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return None

    dur = float(seg["duration"])
    frames = max(2, int(round(dur * fps)))
    move = MOVES[(seg["idx"] - 1) % len(MOVES)]
    zp = _zoompan(move, frames, rcfg["ken_burns_amount"], w, h, fps)

    # Upscale first: zoompan on a small image produces visible stepping.
    vf = (f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,"
          f"crop={w * 2}:{h * 2},{zp},format=yuv420p")

    run(["ffmpeg", "-y", "-loop", "1", "-i", str(src),
         "-vf", vf, "-t", f"{dur:.3f}", "-r", str(fps),
         "-c:v", "libx264", "-preset", rcfg["preset"],
         "-crf", str(rcfg["crf"]), "-pix_fmt", "yuv420p",
         str(dst)])
    return None


# --------------------------------------------------------------------------
def build(project: Project, workers: int | None = None) -> dict:
    step("STEP 6 — render video")
    need_binary("ffmpeg")
    m = project.load()
    project.ensure_dirs()
    rcfg = project.cfg["render"]

    missing = [s["idx"] for s in m["segments"] if not s.get("image")]
    if missing:
        die(f"Missing images for segments {missing} — run `images` first.")
    if any(s.get("duration") is None for s in m["segments"]):
        die("No timings yet — run `align` first.")

    workers = workers or max(2, (os.cpu_count() or 4) - 1)
    info(f'rendering {len(m["segments"])} clips on {workers} workers…')
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda s: _clip(s, project), m["segments"]))

    listing = project.clips_dir / "clips.txt"
    listing.write_text(
        "".join(f'file \'clip_{s["idx"]:04d}.mp4\'\n' for s in m["segments"]),
        encoding="utf-8")
    silent = project.out_dir / "video_silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", str(silent)])
    info("clips concatenated")

    # --- final pass: audio mix + optional burned subtitles ----------------
    music = Path(rcfg["music"]) if rcfg.get("music") else None
    cmd = ["ffmpeg", "-y", "-i", str(silent), "-i", str(project.voice)]
    if music and music.exists():
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        afilter = (f'[2:a]volume={rcfg["music_db"]}dB,'
                   f"afade=t=out:st=0:d=3[bg];"
                   f"[1:a][bg]amix=inputs=2:duration=first:"
                   f"dropout_transition=0[a]")
        cmd += ["-filter_complex", afilter, "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]

    if rcfg["burn_subs"] and project.srt.exists():
        srt = str(project.srt).replace("\\", "/").replace(":", r"\:")
        cmd += ["-vf",
                f'subtitles={srt}:force_style=\'{rcfg["subtitle_style"]}\'',
                "-c:v", "libx264", "-preset", rcfg["preset"],
                "-crf", str(rcfg["crf"])]
    else:
        cmd += ["-c:v", "copy"]

    cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest", str(project.final)]
    run(cmd)

    size_mb = project.final.stat().st_size / 1e6
    info(f"final → {project.final}  ({size_mb:.0f} MB)")
    return m
