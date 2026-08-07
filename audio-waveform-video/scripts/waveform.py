#!/usr/bin/env python3
"""
waveform.py - Render an audio visualizer ("sóng nhạc") onto a video or image.

Builds an ffmpeg filtergraph from a style preset, then runs it (or just prints
the command with --print-cmd so you can tweak it by hand).

Examples
--------
  # Bar spectrum at the bottom of an existing video
  python waveform.py --audio-from-video clip.mp4 --bg clip.mp4 --style bars --out out.mp4

  # Music release video: static cover + song + neon line wave
  python waveform.py --audio song.mp3 --bg cover.jpg --style mirror \
      --color "#00E5FF" --glow --out out.mp4

  # Circular ring waveform around the centre
  python waveform.py --audio song.mp3 --bg "#0B0B12" --style ring --out out.mp4

  # 10-second preview before committing to a 5-minute render
  python waveform.py --audio song.mp3 --bg cover.jpg --style bars --preview 10 --out prev.mp4
"""

import argparse
import os
import shlex
import subprocess
import sys
import tempfile

STYLES = ("bars", "line", "mirror", "dots", "spectrum", "cqt", "scope", "ring")


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def parse_size(s, what="size"):
    try:
        w, h = s.lower().split("x")
        return int(w), int(h)
    except Exception:
        sys.exit(f"[waveform] bad {what}: {s!r} (expected WxH, e.g. 1920x1080)")


def to_ff_color(c):
    """'#00E5FF' -> '0x00E5FF'. Named colors pass through untouched."""
    c = c.strip()
    return "0x" + c[1:] if c.startswith("#") else c


def is_color_literal(s):
    s = s.strip()
    if s.startswith("#") or s.startswith("0x"):
        return True
    return not os.path.exists(s) and "." not in s


def write_polar_maps(src_w, src_h, out_w, out_h, r_inner, r_outer, tmpdir):
    """
    Build remap tables that bend a horizontal waveform strip into a ring.

    For each output pixel we take its angle around the centre as the source X
    (so the strip wraps once around the circle) and its distance from the
    centre as the source Y. Pixels outside [r_inner, r_outer] are pushed off
    the source frame, which remap fills with the `fill` colour.
    """
    import math
    import struct

    cx, cy = out_w / 2.0, out_h / 2.0
    span = max(r_outer - r_inner, 1e-6)
    xmap, ymap = bytearray(), bytearray()

    for y in range(out_h):
        dy = y - cy
        xrow, yrow = bytearray(), bytearray()
        for x in range(out_w):
            dx = x - cx
            r = math.hypot(dx, dy)
            if r < r_inner or r > r_outer:
                sx = sy = 65535  # off-frame -> filled
            else:
                # start the seam at 12 o'clock, run clockwise
                ang = (math.atan2(dx, -dy) % (2 * math.pi)) / (2 * math.pi)
                sx = min(int(ang * src_w), src_w - 1)
                sy = min(int((r - r_inner) / span * src_h), src_h - 1)
            xrow += struct.pack("<H", sx)
            yrow += struct.pack("<H", sy)
        xmap += xrow
        ymap += yrow

    paths = []
    for name, buf in (("xmap.pgm", xmap), ("ymap.pgm", ymap)):
        p = os.path.join(tmpdir, name)
        with open(p, "wb") as f:
            f.write(f"P5\n{out_w} {out_h}\n65535\n".encode())
            f.write(bytes(buf))
        paths.append(p)
    return paths


# --------------------------------------------------------------------------- #
# the visualizer chain
# --------------------------------------------------------------------------- #
def build_viz(style, a, vw, vh, fps, color, bars, win, bar_gap=0.0):
    """Return (filter_string, produces_own_colors). Input label `a`, output raw viz."""
    c = to_ff_color(color)

    if style == "bars":
        # Render only `bars` columns then blow them up with nearest-neighbour so
        # the bars are chunky instead of hair-thin. drawgrid then paints black
        # dividers between them — black is keyed out later, so the dividers
        # become real gaps rather than dark lines.
        cell = max(vw // max(bars, 1), 2)
        gap = int(round(cell * bar_gap))
        gap = min(max(gap, 1 if bar_gap > 0 else 0), cell - 1)
        chain = (
            f"[{a}]showfreqs=s={bars}x{vh}:mode=bar:ascale=log:fscale=log:"
            f"win_size={win}:averaging=1:colors={c},"
            f"scale={cell * bars}:{vh}:flags=neighbor"
        )
        if gap:
            chain += f",drawgrid=w={cell}:h=ih:t={gap}:c=black@1"
        return chain, False
    if style == "line":
        return (
            f"[{a}]showwaves=s={vw}x{vh}:mode=line:rate={fps}:colors={c}:draw=full",
            False,
        )
    if style == "mirror":
        return (
            f"[{a}]showwaves=s={vw}x{vh}:mode=cline:rate={fps}:colors={c}:draw=full",
            False,
        )
    if style == "dots":
        return (
            f"[{a}]showwaves=s={vw}x{vh}:mode=point:rate={fps}:colors={c}:draw=full",
            False,
        )
    if style == "spectrum":
        return (
            f"[{a}]showspectrum=s={vw}x{vh}:slide=scroll:mode=combined:"
            f"color=intensity:scale=log:fscale=log:legend=0",
            True,
        )
    if style == "cqt":
        return (f"[{a}]showcqt=s={vw}x{vh}:fps={fps}:count=6:bar_g=2:sono_g=3", True)
    if style == "scope":
        side = min(vw, vh)
        return (
            f"[{a}]avectorscope=s={side}x{side}:mode=polar:rate={fps}:"
            f"zoom=1.4:draw=line:scale=cbrt",
            True,
        )
    sys.exit(f"[waveform] unknown style {style!r}")


def main():
    p = argparse.ArgumentParser(description="Render an audio waveform over video/image.")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--audio", help="audio file driving the visualizer")
    src.add_argument("--audio-from-video", help="take the audio from this video file")

    p.add_argument("--bg", required=True,
                   help="background: video file, image file, or a colour like '#0B0B12'")
    p.add_argument("--out", help="output file (not needed with --print-cmd)")
    p.add_argument("--style", default="bars", choices=STYLES)
    p.add_argument("--size", default="1920x1080", help="output canvas WxH")
    p.add_argument("--viz-size", default=None,
                   help="visualizer WxH (default: sensible per style)")
    p.add_argument("--pos", default="auto",
                   help="auto | bottom | top | center | 'x,y' in ffmpeg overlay expressions")
    p.add_argument("--margin", type=int, default=80, help="px from the edge for top/bottom")
    p.add_argument("--color", default="#FFFFFF", help="waveform colour (ignored by spectrum/cqt/scope)")
    p.add_argument("--bars", type=int, default=64, help="bar count for --style bars")
    p.add_argument("--bar-gap", type=float, default=0.15,
                   help="gap between bars as a fraction of bar pitch, 0=touching (default 0.15)")
    p.add_argument("--win", type=int, default=2048, help="FFT window for bars/spectrum")
    p.add_argument("--opacity", type=float, default=1.0)
    p.add_argument("--glow", action="store_true", help="add a soft bloom around the waveform")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--preview", type=float, default=None, help="render only N seconds")
    p.add_argument("--crf", type=int, default=20)
    p.add_argument("--preset", default="medium", help="x264 preset")
    p.add_argument("--print-cmd", action="store_true", help="print the ffmpeg command, don't run")
    args = p.parse_args()
    if not args.out and not args.print_cmd:
        sys.exit("[waveform] --out is required (or use --print-cmd)")
    args.out = args.out or "OUTPUT.mp4"

    W, H = parse_size(args.size, "size")
    fps = args.fps

    default_viz = {
        "bars": (int(W * 0.8), int(H * 0.22)),
        "line": (int(W * 0.9), int(H * 0.2)),
        "mirror": (int(W * 0.9), int(H * 0.25)),
        "dots": (int(W * 0.9), int(H * 0.2)),
        "spectrum": (W, int(H * 0.3)),
        "cqt": (W, int(H * 0.35)),
        "scope": (int(H * 0.6), int(H * 0.6)),
        "ring": (int(H * 0.75), int(H * 0.75)),
    }[args.style]
    VW, VH = parse_size(args.viz_size, "viz-size") if args.viz_size else default_viz
    VW += VW % 2
    VH += VH % 2

    audio_path = args.audio or args.audio_from_video
    if not os.path.exists(audio_path):
        sys.exit(f"[waveform] audio not found: {audio_path}")

    tmpdir = tempfile.mkdtemp(prefix="wf_")
    inputs, filters = [], []

    # ---- input 0: audio ---------------------------------------------------- #
    inputs += ["-i", audio_path]

    # ---- input 1: background ----------------------------------------------- #
    bg_is_color = is_color_literal(args.bg)
    if bg_is_color:
        inputs += ["-f", "lavfi", "-i",
                   f"color=c={to_ff_color(args.bg)}:s={W}x{H}:r={fps}"]
        filters.append(f"[1:v]null[bg]")
    else:
        ext = os.path.splitext(args.bg)[1].lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
            inputs += ["-loop", "1", "-framerate", str(fps), "-i", args.bg]
        else:
            inputs += ["-i", args.bg]
        # cover-fit into the canvas, then pin the fps
        filters.append(
            f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps={fps},format=rgba[bg]"
        )

    # ---- the visualizer ----------------------------------------------------- #
    if args.style == "ring":
        strip_w, strip_h = 1200, max(VH // 6, 60)
        r_outer = min(VW, VH) // 2
        r_inner = r_outer - strip_h
        xmap, ymap = write_polar_maps(strip_w, strip_h, VW, VH, r_inner, r_outer, tmpdir)
        inputs += ["-loop", "1", "-framerate", str(fps), "-i", xmap,
                   "-loop", "1", "-framerate", str(fps), "-i", ymap]
        filters.append(
            f"[0:a]showwaves=s={strip_w}x{strip_h}:mode=cline:rate={fps}:"
            f"colors={to_ff_color(args.color)}:draw=full,format=rgb24[strip]"
        )
        filters.append("[2:v]format=gray16le[xm];[3:v]format=gray16le[ym]")
        filters.append("[strip][xm][ym]remap=fill=black[viz0]")
        own_colors = False
    else:
        chain, own_colors = build_viz(args.style, "0:a", VW, VH, fps,
                                      args.color, args.bars, args.win, args.bar_gap)
        filters.append(chain + "[viz0]")

    # black -> transparent. lumakey keeps the anti-aliased edges soft, which a
    # hard colorkey would chew up.
    key = "[viz0]format=rgba,lumakey=threshold=0.015:tolerance=0.10:softness=0.06"
    if args.opacity < 1.0:
        key += f",colorchannelmixer=aa={args.opacity}"
    filters.append(key + "[viz]")

    if args.glow:
        filters.append(
            "[viz]split=2[v1][v2];"
            "[v2]gblur=sigma=14:steps=2,colorchannelmixer=aa=0.85[blur];"
            "[blur][v1]overlay=0:0[vizg]"
        )
        viz_label = "vizg"
    else:
        viz_label = "viz"

    # ---- placement ---------------------------------------------------------- #
    pos = args.pos.strip().lower()
    if pos == "auto":
        pos = "center" if args.style in ("ring", "scope") else "bottom"
    if pos == "bottom":
        xy = f"x=(W-w)/2:y=H-h-{args.margin}"
    elif pos == "top":
        xy = f"x=(W-w)/2:y={args.margin}"
    elif pos == "center":
        xy = "x=(W-w)/2:y=(H-h)/2"
    else:
        x, _, y = args.pos.partition(",")
        xy = f"x={x.strip()}:y={y.strip()}"

    filters.append(f"[bg][{viz_label}]overlay={xy}:format=auto,format=yuv420p[out]")

    # ---- assemble ----------------------------------------------------------- #
    cmd = ["ffmpeg", "-hide_banner", "-y"]
    if args.preview:
        cmd += ["-t", str(args.preview)]
    cmd += inputs
    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[out]", "-map", "0:a",
        "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
    ]
    if args.preview:
        cmd += ["-t", str(args.preview)]
    cmd += [args.out]

    if args.print_cmd:
        print(" ".join(shlex.quote(c) for c in cmd))
        return

    print(f"[waveform] style={args.style} canvas={W}x{H} viz={VW}x{VH} -> {args.out}")
    r = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-4000:])
        sys.exit(f"\n[waveform] ffmpeg failed ({r.returncode})")
    print(f"[waveform] done: {args.out}")


if __name__ == "__main__":
    main()
