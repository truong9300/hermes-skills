"""Cut an object out of one image and move it over another.

Two halves:

  cut()             a still image  → RGBA with the object isolated
  render_segment()  cutout + background → an animated clip

The compositing is what sells it. A cutout pasted flat onto a still looks
pasted. Give the background and the object *different* motion and the eye
reads depth instead — that is the whole trick, and it costs nothing.

Three things stop the "sticker" look, all on by default:
  - the matte is eroded a hair before feathering, which eats the halo of old
    background colour clinging to the edge
  - a soft contact shadow is drawn under the object
  - the object's brightness is nudged toward the background's

Manifest usage — put `composite` on a segment:

    "composite": {
      "background": "images/img_0007.png",
      "source": "raw/car.jpg",        # cut automatically, cached
      "scale": 0.55,                  # fraction of frame width
      "position": [0.60, 0.72],       # anchor, 0-1, of the object's centre
      "motion": "parallax_in",
      "shadow": true,
      "match_tone": 0.35
    }

Use `"object": "cutouts/car.png"` instead of `source` if you already have a
transparent PNG.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from .common import Project, die, info, need_binary

MOTIONS = ("parallax_in", "parallax_out", "drift_left", "drift_right", "float")


def _ease(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return 4 * t ** 3 if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


# --------------------------------------------------------------------------
# cutting
# --------------------------------------------------------------------------
def _cut_rembg(img):
    try:
        from rembg import remove
    except ImportError:
        die("pip install rembg  (downloads a 176 MB model on first run)")
    return remove(img)


def _cut_chroma(img, tolerance: int = 34):
    """For images generated on a deliberately plain background.

    Far more reliable than any model, and instant — so when you control the
    prompt, ask for 'isolated on a plain flat background' and use this.
    """
    import numpy as np
    from PIL import Image

    a = np.array(img.convert("RGB")).astype(np.int16)
    h, w, _ = a.shape
    corners = np.stack([a[0, 0], a[0, w - 1], a[h - 1, 0], a[h - 1, w - 1]])
    key = corners.mean(axis=0)
    dist = np.sqrt(((a - key) ** 2).sum(axis=2))
    alpha = np.clip((dist - tolerance) * 8, 0, 255).astype(np.uint8)

    out = np.dstack([np.array(img.convert("RGB")), alpha])
    return Image.fromarray(out, "RGBA")


def _cut_grabcut(img, bbox: list[int], iters: int = 5):
    import cv2
    import numpy as np
    from PIL import Image

    bgr = cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    mask = np.zeros(bgr.shape[:2], np.uint8)
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    x0, y0, x1, y1 = bbox
    cv2.grabCut(bgr, mask, (x0, y0, x1 - x0, y1 - y0), bgd, fgd, iters,
                cv2.GC_INIT_WITH_RECT)
    keep = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0)
    out = np.dstack([np.array(img.convert("RGB")), keep.astype(np.uint8)])
    return Image.fromarray(out, "RGBA")


def _clean_edge(rgba, erode_px: int = 1, feather_px: float = 1.6):
    """Eat the fringe, then soften. Skipping this is why cutouts look cheap."""
    import cv2
    import numpy as np
    from PIL import Image

    a = np.array(rgba)
    alpha = a[:, :, 3]
    if erode_px > 0:
        k = np.ones((erode_px * 2 + 1,) * 2, np.uint8)
        alpha = cv2.erode(alpha, k, iterations=1)
    if feather_px > 0:
        alpha = cv2.GaussianBlur(alpha, (0, 0), feather_px)
    a[:, :, 3] = alpha
    return Image.fromarray(a, "RGBA")


def _trim(rgba):
    box = rgba.getbbox()
    return rgba.crop(box) if box else rgba


def cut(src: Path, dst: Path, method: str = "rembg",
        bbox: list[int] | None = None, erode: int = 1,
        feather: float = 1.6, trim: bool = True) -> Path:
    from PIL import Image

    if not src.exists():
        die(f"source image not found: {src}")
    img = Image.open(src).convert("RGB")

    if method == "rembg":
        out = _cut_rembg(img)
    elif method == "chroma":
        out = _cut_chroma(img)
    elif method == "grabcut":
        if not bbox:
            die("grabcut needs a bbox: [x0, y0, x1, y1]")
        out = _cut_grabcut(img, bbox)
    else:
        die(f"unknown cutout method: {method}")

    out = _clean_edge(out, erode, feather)
    if trim:
        out = _trim(out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst)

    import numpy as np
    kept = (np.array(out)[:, :, 3] > 200).mean() * 100
    info(f"cut {src.name} → {dst.name}  ({out.size[0]}×{out.size[1]}, "
         f"{kept:.0f}% opaque)")
    if kept < 2:
        info("WARNING almost nothing was kept — wrong method for this image?")
    if kept > 92:
        info("WARNING almost nothing was removed — the object may fill the frame")
    return dst


# --------------------------------------------------------------------------
# compositing
# --------------------------------------------------------------------------
def _motion(kind: str, p: float, t: float):
    """→ (bg_zoom, bg_dx, fg_scale_mult, fg_dx, fg_dy) in frame fractions."""
    e = _ease(p)
    if kind == "parallax_in":
        return 1.0 + 0.06 * e, 0.0, 1.0 + 0.14 * e, 0.0, -0.010 * e
    if kind == "parallax_out":
        return 1.06 - 0.06 * e, 0.0, 1.14 - 0.14 * e, 0.0, 0.010 * e
    if kind == "drift_left":
        return 1.05, 0.020 * e, 1.02, -0.055 * e, 0.0
    if kind == "drift_right":
        return 1.05, -0.020 * e, 1.02, 0.055 * e, 0.0
    if kind == "float":
        return 1.0 + 0.03 * e, 0.0, 1.0 + 0.02 * e, 0.0, \
            -0.012 * math.sin(t * 2 * math.pi * 0.28)
    die(f"unknown motion: {kind}  (use one of {MOTIONS})")


def _tone_match(fg, bg_crop, strength: float):
    """Nudge the object's luminance toward the plate it now sits on."""
    if strength <= 0:
        return fg
    import numpy as np
    from PIL import Image

    f = np.array(fg).astype(np.float32)
    alpha = f[:, :, 3:4] / 255.0
    if alpha.sum() < 1:
        return fg
    fg_l = (f[:, :, :3] * alpha).sum() / (alpha.sum() * 3)
    bg_l = float(np.array(bg_crop.convert("RGB")).mean())
    if fg_l < 1:
        return fg
    gain = 1.0 + (bg_l / fg_l - 1.0) * strength
    f[:, :, :3] = np.clip(f[:, :, :3] * gain, 0, 255)
    return Image.fromarray(f.astype(np.uint8), "RGBA")


def _shadow(fg, blur: float, opacity: float):
    import numpy as np
    from PIL import Image, ImageFilter

    a = np.array(fg)[:, :, 3]
    sh = np.zeros((*a.shape, 4), np.uint8)
    sh[:, :, 3] = (a.astype(np.float32) * opacity).astype(np.uint8)
    return Image.fromarray(sh, "RGBA").filter(
        ImageFilter.GaussianBlur(blur))


def render_composite(spec: dict, out: Path, duration: float, fps: int,
                     w: int, h: int, base_dir: Path,
                     led_path=None) -> None:
    from PIL import Image

    bg_path = base_dir / spec["background"]
    if not bg_path.exists():
        die(f"background not found: {bg_path}")

    # object: use the prepared PNG, or cut the source once and cache it
    if spec.get("object"):
        obj_path = base_dir / spec["object"]
    else:
        src = base_dir / spec["source"]
        obj_path = base_dir / "cutouts" / (src.stem + ".png")
        if not obj_path.exists():
            cut(src, obj_path, spec.get("method", "rembg"),
                spec.get("bbox"), spec.get("erode", 1),
                spec.get("feather", 1.6))

    bg_full = Image.open(bg_path).convert("RGB")
    fg_full = Image.open(obj_path).convert("RGBA")

    # background pre-scaled once, generously, so per-frame crops stay sharp
    big_w, big_h = int(w * 1.3), int(h * 1.3)
    scale = max(big_w / bg_full.width, big_h / bg_full.height)
    bg_big = bg_full.resize((max(big_w, int(bg_full.width * scale)),
                             max(big_h, int(bg_full.height * scale))),
                            Image.LANCZOS)

    motion = spec.get("motion", "parallax_in")
    base_scale = float(spec.get("scale", 0.5))
    ax, ay = spec.get("position", [0.5, 0.62])
    want_shadow = bool(spec.get("shadow", True))
    tone = float(spec.get("match_tone", 0.35))

    need_binary("ffmpeg")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
           "-r", str(fps), "-i", "-"]
    if led_path:
        cmd += ["-i", str(led_path), "-filter_complex",
                "[0:v][1:v]overlay=0:0:eof_action=pass:format=auto[v]",
                "-map", "[v]"]
    cmd += ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    n = max(2, int(round(duration * fps)))
    toned = None
    try:
        for f in range(n):
            p = f / (n - 1)
            bz, bdx, fs, fdx, fdy = _motion(motion, p, f / fps)

            # --- background crop -------------------------------------
            cw, ch = int(bg_big.width / bz), int(bg_big.height / bz)
            cw = min(cw, bg_big.width)
            ch = min(ch, bg_big.height)
            ox = int((bg_big.width - cw) / 2 + bdx * bg_big.width)
            oy = int((bg_big.height - ch) / 2)
            ox = max(0, min(ox, bg_big.width - cw))
            oy = max(0, min(oy, bg_big.height - ch))
            frame = bg_big.crop((ox, oy, ox + cw, oy + ch)).resize(
                (w, h), Image.LANCZOS)

            # --- object ----------------------------------------------
            tw = max(2, int(w * base_scale * fs))
            th = max(2, int(fg_full.height * (tw / fg_full.width)))
            obj = fg_full.resize((tw, th), Image.LANCZOS)
            if tone > 0 and toned is None:
                toned = True
                obj = _tone_match(obj, frame, tone)
                fg_full = obj.resize(fg_full.size, Image.LANCZOS)
            cx = int((ax + fdx) * w - tw / 2)
            cy = int((ay + fdy) * h - th / 2)

            if want_shadow:
                sh = _shadow(obj, blur=max(6, tw * 0.02),
                             opacity=float(spec.get("shadow_opacity", 0.42)))
                frame.paste(sh, (cx + int(tw * 0.02), cy + int(th * 0.035)), sh)
            frame.paste(obj, (cx, cy), obj)

            proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()

    if proc.returncode != 0 or not out.exists():
        die(f"ffmpeg failed writing {out}")


def render_segment(seg: dict, project: Project, led_path=None) -> Path:
    p = project.cfg["project"]
    dst = project.clips_dir / f'clip_{seg["idx"]:04d}.mp4'
    spec = seg["composite"]
    info(f'composite shot {seg["idx"]} '
         f'({spec.get("motion", "parallax_in")})')
    from . import led as _led
    render_composite(spec, dst, float(seg["duration"]),
                     p["fps"], p["width"], p["height"], project.dir,
                     led_path if _led.wanted(seg, project) else None)
    return dst
