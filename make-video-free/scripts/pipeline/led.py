"""LED rim — a glowing rectangle around the frame at every cut.

The overlay is rendered once per project as a short clip with a real alpha
channel (QuickTime RLE, lossless), then laid over the first moments of every
shot. One render, reused sixty times; the per-shot cost is a cheap overlay
rather than another pass of drawing.

Three modes:
  flash   snaps on at the cut and decays        — reads as an edit, not decor
  pulse   two soft beats                        — calmer, good for slow pieces
  sweep   a bright arc runs around the border   — the most "LED" of the three

The envelope matters more than the colour. A light that fades in as slowly as
it fades out looks like a mistake; a real cut has a hard attack and a long
tail, which is what `flash` does.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from .common import Project, die, info, need_binary

DEFAULTS = {
    "enabled": True,
    "mode": "flash",          # flash | pulse | sweep
    "duration": 0.55,
    "color": "#E8A33D",
    "thickness": 8,
    "inset": 0,
    "glow": 26,               # blur radius of the bloom, px
    "intensity": 1.0,         # 0-1.5; above 1 the core blows out to white
    "sweep_width": 0.14,      # sweep only: arc length as a fraction of the rim
    "sweep_base": 0.22,       # sweep only: how lit the rest of the rim stays
    "first_shot": False,      # flash on shot 1 as well
}


def _rgb(hex_colour: str) -> tuple[int, int, int]:
    h = hex_colour.lstrip("#")
    if len(h) != 6:
        die(f"led.color must be #RRGGBB, got {hex_colour!r}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


# --------------------------------------------------------------------------
def _rim_maps(w: int, h: int, cfg: dict):
    """→ (mask, s) where mask marks rim pixels and s is their position 0-1."""
    import numpy as np

    t = int(cfg["thickness"])
    ins = int(cfg["inset"])
    x0, y0 = ins, ins
    x1, y1 = w - 1 - ins, h - 1 - ins
    if x1 - x0 < 4 * t or y1 - y0 < 4 * t:
        die("led.inset/thickness leave no room for the rim")

    ys, xs = np.mgrid[0:h, 0:w]
    on_top = (ys >= y0) & (ys < y0 + t) & (xs >= x0) & (xs <= x1)
    on_bot = (ys <= y1) & (ys > y1 - t) & (xs >= x0) & (xs <= x1)
    on_left = (xs >= x0) & (xs < x0 + t) & (ys >= y0) & (ys <= y1)
    on_right = (xs <= x1) & (xs > x1 - t) & (ys >= y0) & (ys <= y1)
    mask = on_top | on_bot | on_left | on_right

    W = float(x1 - x0)
    H = float(y1 - y0)
    per = 2 * (W + H)
    s = np.zeros((h, w), np.float32)
    # clockwise from the top-left corner
    s = np.where(on_top, (xs - x0) / per, s)
    s = np.where(on_right, (W + (ys - y0)) / per, s)
    s = np.where(on_bot, (W + H + (x1 - xs)) / per, s)
    s = np.where(on_left, (2 * W + H + (y1 - ys)) / per, s)
    return mask, s


def _envelope(mode: str, p: float) -> float:
    """Brightness over the life of the effect, p in 0-1."""
    import math
    if mode == "flash":
        # hard attack, long tail
        if p < 0.08:
            return p / 0.08
        return math.exp(-(p - 0.08) * 5.2)
    if mode == "pulse":
        return abs(math.sin(p * math.pi * 2)) * (1 - p * 0.55)
    if mode == "sweep":
        # stays lit while the arc travels, then drops
        return min(1.0, p / 0.10) * (1.0 if p < 0.72 else (1 - p) / 0.28)
    die(f"unknown led.mode: {mode}")


def _frames(w: int, h: int, fps: int, cfg: dict):
    import cv2
    import numpy as np

    mask, s = _rim_maps(w, h, cfg)
    r, g, b = _rgb(cfg["color"])
    n = max(2, int(round(cfg["duration"] * fps)))
    glow = float(cfg["glow"])
    gain = float(cfg["intensity"])
    mode = cfg["mode"]

    base_rim = mask.astype(np.float32)
    for f in range(n):
        p = f / (n - 1)
        env = max(0.0, _envelope(mode, p)) * gain

        if mode == "sweep":
            head = p / 0.72 if p < 0.72 else 1.0
            d = np.abs(s - head)
            d = np.minimum(d, 1.0 - d)              # wrap around the corner
            arc = np.exp(-(d / max(cfg["sweep_width"], 1e-3)) ** 2 * 4.0)
            rim = base_rim * (cfg["sweep_base"] + (1 - cfg["sweep_base"]) * arc)
        else:
            rim = base_rim

        core = rim * env
        bloom = cv2.GaussianBlur(core, (0, 0), glow) * 1.9 if glow > 0 else 0
        total = np.clip(core + bloom, 0, 1.6)

        alpha = np.clip(total, 0, 1)
        # the hottest part of the rim washes out toward white, like a real LED
        hot = np.clip(total - 1.0, 0, 1)[..., None]
        rgb = np.stack([np.full((h, w), r, np.float32),
                        np.full((h, w), g, np.float32),
                        np.full((h, w), b, np.float32)], axis=2)
        rgb = rgb + (255 - rgb) * hot

        out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
        yield out


# --------------------------------------------------------------------------
def ensure_overlay(project: Project) -> Path | None:
    """Render (or reuse) the LED clip for this project."""
    cfg = {**DEFAULTS, **(project.cfg.get("led") or {})}
    if not cfg["enabled"]:
        return None

    p = project.cfg["project"]
    w, h, fps = p["width"], p["height"], p["fps"]
    dst = project.dir / "led.mov"

    # cache key: rebuild only when the look actually changed
    stamp = project.dir / ".led.stamp"
    key = repr(sorted(cfg.items())) + f"|{w}x{h}@{fps}"
    if dst.exists() and stamp.exists() and stamp.read_text() == key:
        return dst

    try:
        import cv2  # noqa: F401
        import numpy  # noqa: F401
    except ImportError:
        die("pip install opencv-python numpy   (needed for the LED overlay)")

    need_binary("ffmpeg")
    info(f'building LED overlay ({cfg["mode"]}, {cfg["duration"]}s)')
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
         "-r", str(fps), "-i", "-",
         "-an", "-c:v", "qtrle", "-pix_fmt", "argb", str(dst)],
        stdin=subprocess.PIPE)
    try:
        for frame in _frames(w, h, fps, cfg):
            proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()
    if proc.returncode != 0 or not dst.exists():
        die("ffmpeg failed writing led.mov")

    stamp.write_text(key)
    info(f"led.mov → {dst.stat().st_size / 1e6:.1f} MB")
    return dst


def wanted(seg: dict, project: Project) -> bool:
    """Does this shot get the rim?"""
    cfg = {**DEFAULTS, **(project.cfg.get("led") or {})}
    if not cfg["enabled"]:
        return False
    if seg.get("led") is False:          # per-shot opt out
        return False
    if seg["idx"] == 1 and not cfg["first_shot"]:
        return False
    return True


def overlay_chain(video_label: str) -> tuple[str, str]:
    """→ (filter fragment, output label) putting the rim over `video_label`."""
    return (f"[{video_label}][led]overlay=0:0:eof_action=pass:format=auto[vled]",
            "vled")
