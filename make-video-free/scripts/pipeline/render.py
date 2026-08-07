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

from . import led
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


def _clip(seg: dict, project: Project,
          led_path=None) -> str | None:
    pcfg = project.cfg["project"]
    rcfg = project.cfg["render"]
    fps, w, h = pcfg["fps"], pcfg["width"], pcfg["height"]

    dst = project.clips_dir / f'clip_{seg["idx"]:04d}.mp4'

    # A chart shot draws its own picture instead of using a generated image.
    if seg.get("chart"):
        if not dst.exists():
            from . import chart
            chart.render_segment(seg, project, led_path)
        return None

    # A composite shot moves a cutout object over a separate background.
    if seg.get("composite"):
        if not dst.exists():
            from . import cutout
            cutout.render_segment(seg, project, led_path)
        return None

    src = project.images_dir / seg["image"]
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return None

    dur = float(seg["duration"])
    frames = max(2, int(round(dur * fps)))
    move = MOVES[(seg["idx"] - 1) % len(MOVES)]
    zp = _zoompan(move, frames, rcfg["ken_burns_amount"], w, h, fps)

    # Upscale first: zoompan on a small image produces visible stepping.
    vf = (f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,"
          f"crop={w * 2}:{h * 2},{zp},format=yuv420p")

    cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(src)]
    if led_path and led.wanted(seg, project):
        chain, out_label = led.overlay_chain("bg")
        cmd += ["-i", str(led_path), "-filter_complex",
                f"[0:v]{vf}[bg];" + chain.replace("[led]", "[1:v]"),
                "-map", f"[{out_label}]"]
    else:
        cmd += ["-vf", vf]
    cmd += ["-t", f"{dur:.3f}", "-r", str(fps),
            "-c:v", "libx264", "-preset", rcfg["preset"],
            "-crf", str(rcfg["crf"]), "-pix_fmt", "yuv420p", str(dst)]
    run(cmd)
    return None


# --------------------------------------------------------------------------
def build(project: Project, workers: int | None = None) -> dict:
    step("STEP 6 — render video")
    need_binary("ffmpeg")
    m = project.load()
    project.ensure_dirs()
    rcfg = project.cfg["render"]

    missing = [s["idx"] for s in m["segments"]
               if not s.get("image") and not s.get("chart")
               and not s.get("composite")]
    if missing:
        die(f"Missing images for segments {missing} — run `images` first.")
    if any(s.get("duration") is None for s in m["segments"]):
        die("No timings yet — run `align` first.")

    led_path = led.ensure_overlay(project)
    workers = workers or max(2, (os.cpu_count() or 4) - 1)
    info(f'rendering {len(m["segments"])} clips on {workers} workers…')
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda s: _clip(s, project, led_path),
                      m["segments"]))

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

    ass = project.out_dir / "subs.ass"
    kara_on = (project.cfg.get("karaoke") or {}).get("enabled", True)
    subs_file = ass if (kara_on and ass.exists()) else project.srt

    if rcfg["burn_subs"] and subs_file.exists():
        path = str(subs_file).replace("\\", "/").replace(":", r"\:")
        # An .ass file carries its own styling; forcing a style would
        # overwrite the karaoke colours.
        vf = (f"subtitles={path}" if subs_file.suffix == ".ass"
              else f'subtitles={path}:force_style=\'{rcfg["subtitle_style"]}\'')
        info(f"burning {subs_file.name}")
        cmd += ["-vf", vf,
                "-c:v", "libx264", "-preset", rcfg["preset"],
                "-crf", str(rcfg["crf"])]
    else:
        cmd += ["-c:v", "copy"]

    cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest", str(project.final)]
    run(cmd)

    size_mb = project.final.stat().st_size / 1e6
    info(f"final → {project.final}  ({size_mb:.0f} MB)")
    return m
