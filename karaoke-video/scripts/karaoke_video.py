#!/usr/bin/env python3
"""
Render a karaoke video (background + wipe-highlighted lyrics + audio) to MP4
using ffmpeg + an ASS karaoke subtitle track.

See ../SKILL.md for the full usage guide. Run with --help for all flags.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

# ----------------------------------------------------------------------------
# Lyrics parsing
# ----------------------------------------------------------------------------

LRC_LINE_RE = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)")
LRC_META_RE = re.compile(r"\[(ti|ar):(.*)\]")


def parse_lyrics(path: Path, fmt: str):
    """Return (lines, title, artist).

    lines: list of {"text": str, "time": float|None}
    fmt: "auto" | "txt" | "lrc"
    """
    raw = path.read_text(encoding="utf-8")
    if fmt == "auto":
        fmt = "lrc" if path.suffix.lower() == ".lrc" else "txt"

    if fmt == "txt":
        lines = [{"text": t.strip(), "time": None} for t in raw.splitlines() if t.strip()]
        return lines, None, None

    # LRC. Multiple lines can share a timestamp; a bare "[00:00.00]" tag is
    # treated as "no real timing" IF more than one line uses it, since that's
    # exactly the placeholder the Karaoke Studio web app (index.html) writes
    # for lines the user never manually synced (see exportLrc() in the app).
    # A single genuine cold-open line at 0:00 is kept as a real anchor.
    parsed = []
    title = artist = None
    zero_count = 0
    for raw_line in raw.splitlines():
        m = LRC_LINE_RE.match(raw_line.strip())
        if m:
            t = int(m.group(1)) * 60 + float(m.group(2))
            text = m.group(3).strip()
            if not text:
                continue
            if t == 0.0:
                zero_count += 1
            parsed.append({"text": text, "time": t})
            continue
        meta = LRC_META_RE.match(raw_line.strip())
        if meta:
            if meta.group(1) == "ti":
                title = meta.group(2).strip()
            else:
                artist = meta.group(2).strip()

    if zero_count > 1:
        seen_zero_first = False
        for l in parsed:
            if l["time"] == 0.0:
                if not seen_zero_first:
                    seen_zero_first = True
                else:
                    l["time"] = None

    return parsed, title, artist


# ----------------------------------------------------------------------------
# Timing: fill in un-timed lines by spreading them across anchors / duration.
# This mirrors effectiveTimes() in index.html so a song synced (partially or
# fully) in the Karaoke Studio web app behaves identically here.
# ----------------------------------------------------------------------------

def effective_times(lines, duration, intro=0.0):
    """intro: seconds of instrumental lead-in before any line is actually
    sung. Only affects lines that have no real anchor to work from (pure
    auto-pace, or lines before the first real anchor) -- once a real
    timestamp exists, that already correctly reflects where singing
    starts, intro or not. Without this, auto-pacing a song with a long
    instrumental intro spreads all lines starting at t=0 and ends up
    several lines ahead of the actual vocals for the whole song."""
    n = len(lines)
    if n == 0:
        return []
    intro = min(intro, duration)
    anchors = [(i, l["time"]) for i, l in enumerate(lines) if l["time"] is not None]
    eff = [0.0] * n
    if not anchors:
        step = (duration - intro) / n
        return [intro + i * step for i in range(n)]
    anchors.sort(key=lambda a: a[0])
    first_idx, first_time = anchors[0]
    base = intro if intro < first_time else 0.0
    for i in range(first_idx):
        eff[i] = base + (first_time - base) * (i / (first_idx + 1))
    eff[first_idx] = first_time
    for a in range(len(anchors) - 1):
        i0, t0 = anchors[a]
        i1, t1 = anchors[a + 1]
        gap = i1 - i0
        for i in range(i0 + 1, i1):
            eff[i] = t0 + (t1 - t0) * ((i - i0) / gap)
        eff[i1] = t1
    last_idx, last_time = anchors[-1]
    remain = n - 1 - last_idx
    if remain > 0:
        avail = max(duration - last_time, remain)
        step = avail / (remain + 1)
        for k in range(1, remain + 1):
            eff[last_idx + k] = last_time + step * k
    return eff


# ----------------------------------------------------------------------------
# ASS subtitle generation
# ----------------------------------------------------------------------------

def hex_to_ass_color(hex_color: str, alpha: int = 0) -> str:
    """'#ffc94d' -> '&HAABBGGRR' (ASS stores colors reversed, alpha 00=opaque)."""
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def ass_escape(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")")


def ass_timestamp(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    cs = int(round((t - int(t)) * 100))
    if cs == 100:
        cs = 0
        s += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def karaoke_wipe_text(text: str, start: float, end: float) -> str:
    """Split into grapheme-ish units and give each a \\kf tag so the color
    wipe sweeps smoothly across the whole line, similar to the pixel-based
    wipe in the web app's drawWipeLine()."""
    text = unicodedata.normalize("NFC", text)
    units = list(text)
    if not units:
        return ""
    dur_cs = max(1, int(round((end - start) * 100)))
    per = max(1, dur_cs // len(units))
    remainder = dur_cs - per * len(units)
    out = []
    for i, ch in enumerate(units):
        d = per + (remainder if i == len(units) - 1 else 0)
        out.append(f"{{\\kf{d}}}{ass_escape(ch)}")
    return "".join(out)


ASS_HEADER_TMPL = """[Script Info]
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: {w}
PlayResY: {h}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Active,{font},{fs},{hl},{base},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},{shadow},5,60,60,40,1
Style: Next,{font},{fs_next},{next_color},{next_color},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline_next},{shadow_next},5,60,60,40,1
Style: Meta,{font},{fs_meta},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,7,46,46,30,1
Style: MetaSub,{font},{fs_meta_sub},&HB3FFFFFF,&HB3FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,7,46,46,4,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def build_ass(lines, eff_times, duration, style, title, artist):
    w, h = style["w"], style["h"]
    scale = h / 720
    fs = round(style["font_size"] * scale)
    fs_next = round(fs * 0.62)
    fs_meta = round(30 * scale)
    fs_meta_sub = round(20 * scale)
    outline = max(2, round(fs * 0.045))
    outline_next = max(1, round(fs_next * 0.05))

    header = ASS_HEADER_TMPL.format(
        w=w, h=h, font=style["font"],
        fs=fs, fs_next=fs_next, fs_meta=fs_meta, fs_meta_sub=fs_meta_sub,
        hl=hex_to_ass_color(style["highlight_color"]),
        base=hex_to_ass_color(style["base_color"]),
        next_color="&HB3FFFFFF",
        outline=outline, shadow=max(1, outline // 2),
        outline_next=outline_next, shadow_next=1,
    )

    events = []
    cx, cy = w // 2, round(h * 0.5)
    cy_next = round(h * 0.5 + fs * 1.35)

    n = len(lines)
    for i in range(n):
        start = eff_times[i] + style["offset"]
        end = (eff_times[i + 1] if i + 1 < n else eff_times[i] + 3) + style["offset"]
        end = max(end, start + 0.2)
        text = karaoke_wipe_text(lines[i]["text"], start, end)
        events.append(
            f"Dialogue: 0,{ass_timestamp(start)},{ass_timestamp(end)},Active,,0,0,0,,"
            f"{{\\an5\\pos({cx},{cy})}}{text}"
        )
        if style["show_next"] and i + 1 < n:
            nxt = ass_escape(lines[i + 1]["text"])
            events.append(
                f"Dialogue: 0,{ass_timestamp(start)},{ass_timestamp(end)},Next,,0,0,0,,"
                f"{{\\an5\\pos({cx},{cy_next})}}{nxt}"
            )

    if n and eff_times[0] + style["offset"] > 0.15:
        intro_text = ass_escape(title or lines[0]["text"])
        events.append(
            f"Dialogue: 0,0:00:00.00,{ass_timestamp(eff_times[0] + style['offset'])},Active,,0,0,0,,"
            f"{{\\an5\\pos({cx},{cy})}}{intro_text}"
        )

    if style["show_meta"] and (title or artist):
        end_ts = ass_timestamp(duration)
        if title:
            events.append(f"Dialogue: 0,0:00:00.00,{end_ts},Meta,,0,0,0,,{ass_escape(title)}")
        if artist:
            events.append(f"Dialogue: 0,0:00:00.00,{end_ts},MetaSub,,0,0,0,,{ass_escape(artist)}")

    return header + "\n".join(events) + "\n"


# ----------------------------------------------------------------------------
# Background
# ----------------------------------------------------------------------------

GRADIENT_PRESETS = [
    ("#2b1055", "#7597de"), ("#0f2027", "#2c5364"), ("#42275a", "#734b6d"),
    ("#ff512f", "#dd2476"), ("#1a2a6c", "#b21f1f"), ("#000428", "#004e92"),
    ("#232526", "#414345"), ("#134e5e", "#71b280"),
]


def make_gradient_png(out_path: Path, c1: str, c2: str, w: int, h: int):
    import numpy as np
    from PIL import Image

    def hex_rgb(hx):
        hx = hx.lstrip("#")
        return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))

    r1, g1, b1 = hex_rgb(c1)
    r2, g2, b2 = hex_rgb(c2)

    xs = np.linspace(0, 1, w)
    ys = np.linspace(0, 1, h)
    xx, yy = np.meshgrid(xs, ys)
    frac = (xx + yy) / 2  # diagonal blend, matches the app's linear-gradient(135deg,...)

    rgb = np.empty((h, w, 3), dtype=np.float32)
    rgb[..., 0] = r1 + (r2 - r1) * frac
    rgb[..., 1] = g1 + (g2 - g1) * frac
    rgb[..., 2] = b1 + (b2 - b1) * frac

    # smooth radial vignette (darken toward the edges), same idea as the
    # canvas app's radial-gradient overlay in draw()
    cx, cy = (w - 1) / 2, (h - 1) / 2
    dx = (np.arange(w) - cx) / (w / 2)
    dy = (np.arange(h) - cy) / (h / 2)
    dxx, dyy = np.meshgrid(dx, dy)
    dist = np.sqrt(dxx ** 2 + dyy ** 2)
    vignette = np.clip((dist - 0.35) / 0.9, 0, 1) * 0.55  # 0 = no darkening, 0.55 = strongest
    rgb *= (1 - vignette[..., None])

    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    img.save(out_path)


# ----------------------------------------------------------------------------
# ffmpeg helpers
# ----------------------------------------------------------------------------

def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def run_ffmpeg(args, log_path: Path):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    with open(log_path, "w") as f:
        f.write("$ " + " ".join(cmd) + "\n\n")
        proc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    if proc.returncode != 0:
        log = log_path.read_text()
        raise RuntimeError(f"ffmpeg failed (see {log_path}):\n{log[-4000:]}")


def pick_font(requested: str) -> str:
    if requested:
        return requested
    try:
        out = subprocess.run(["fc-list"], capture_output=True, text=True, check=True).stdout
    except FileNotFoundError:
        return "DejaVu Sans"
    for candidate in ("DejaVu Sans", "Noto Sans", "Liberation Sans", "Arial"):
        if candidate in out:
            return candidate
    return "sans-serif"


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Render a karaoke video from audio + lyrics.")
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--lyrics", required=True, type=Path, help="Plain .txt (one line per lyric) or .lrc")
    p.add_argument("--lyrics-format", choices=["auto", "txt", "lrc"], default="auto")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--title", default=None)
    p.add_argument("--artist", default=None)
    p.add_argument("--resolution", default="1280x720", help="WxH, e.g. 1920x1080")
    p.add_argument("--bg-preset", type=int, default=None, choices=range(1, 9),
                    help="1-8, same gradients as the Karaoke Studio web app")
    p.add_argument("--bg-gradient", default=None, help="two hex colors, e.g. '#2b1055,#7597de'")
    p.add_argument("--bg-image", type=Path, default=None)
    p.add_argument("--bg-video", type=Path, default=None)
    p.add_argument("--font", default=None, help="Font family available to fontconfig (default: auto-detect)")
    p.add_argument("--font-size", type=int, default=64, help="Active-line size at 720p baseline")
    p.add_argument("--base-color", default="#ffffff")
    p.add_argument("--highlight-color", default="#ffc94d")
    p.add_argument("--no-next-line", action="store_true")
    p.add_argument("--no-meta", action="store_true")
    p.add_argument("--offset", type=float, default=0.0, help="Shift all lyric timing by N seconds")
    p.add_argument("--intro", type=float, default=0.0,
                    help="Seconds of instrumental lead-in before singing starts. Only affects "
                         "lines with no real timestamp to anchor to (pure auto-pace, or lines "
                         "before the first real anchor) -- keeps them from starting at t=0 "
                         "through the intro. Irrelevant once real timestamps cover a line.")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--crf", type=int, default=18)
    p.add_argument("--keep-work", action="store_true", help="Keep the .ass/.png work files next to --out")
    args = p.parse_args()

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        sys.exit("ffmpeg/ffprobe not found on PATH. Install ffmpeg first (e.g. apt-get install ffmpeg).")
    if not args.audio.is_file():
        sys.exit(f"Audio file not found: {args.audio}")
    if not args.lyrics.is_file():
        sys.exit(f"Lyrics file not found: {args.lyrics}")
    for label, path in (("--bg-image", args.bg_image), ("--bg-video", args.bg_video)):
        if path and not path.is_file():
            sys.exit(f"{label} file not found: {path}")

    w, h = (int(v) for v in args.resolution.lower().split("x"))
    work_dir = args.out.parent / f".{args.out.stem}_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    lines, lrc_title, lrc_artist = parse_lyrics(args.lyrics, args.lyrics_format)
    if not lines:
        sys.exit(f"No lyric lines found in {args.lyrics}")
    title = args.title or lrc_title
    artist = args.artist or lrc_artist

    duration = ffprobe_duration(args.audio)
    eff_times = effective_times(lines, duration, intro=args.intro)

    style = {
        "w": w, "h": h,
        "font": pick_font(args.font),
        "font_size": args.font_size,
        "base_color": args.base_color,
        "highlight_color": args.highlight_color,
        "show_next": not args.no_next_line,
        "show_meta": not args.no_meta,
        "offset": args.offset,
    }
    ass_content = build_ass(lines, eff_times, duration, style, title, artist)
    ass_path = work_dir / "lyrics.ass"
    ass_path.write_text(ass_content, encoding="utf-8")

    # background source
    bg_kind = "image"
    if args.bg_video:
        bg_kind, bg_path = "video", args.bg_video
    elif args.bg_image:
        bg_kind, bg_path = "image", args.bg_image
    else:
        c1, c2 = GRADIENT_PRESETS[(args.bg_preset or 1) - 1]
        if args.bg_gradient:
            c1, c2 = [c.strip() for c in args.bg_gradient.split(",")]
        bg_path = work_dir / "bg_gradient.png"
        make_gradient_png(bg_path, c1, c2, w, h)

    ass_filter_path = str(ass_path).replace("\\", "\\\\").replace(":", "\\:")
    scale_crop = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    # a user-supplied photo needs dimming for text legibility; the generated
    # gradient already bakes in a vignette, so leave it untouched.
    dim = "eq=brightness=-0.10," if bg_kind == "image" and args.bg_image else ""
    vf = f"{dim}{scale_crop},ass='{ass_filter_path}'"

    ffmpeg_args = []
    if bg_kind == "video":
        # -t on the looped input caps how much ffmpeg ever has to decode;
        # relying on -shortest alone here made ffmpeg treat the loop as
        # unbounded and it would grind for many minutes on a short clip.
        ffmpeg_args += ["-stream_loop", "-1", "-t", f"{duration:.3f}", "-i", str(bg_path)]
    else:
        ffmpeg_args += ["-loop", "1", "-i", str(bg_path)]
    ffmpeg_args += ["-i", str(args.audio)]
    ffmpeg_args += [
        "-vf", vf,
        "-r", str(args.fps),
        "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
    ]
    if bg_kind != "video":
        ffmpeg_args += ["-tune", "stillimage"]
    ffmpeg_args += [
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(args.out),
    ]

    log_path = work_dir / "ffmpeg.log"
    run_ffmpeg(ffmpeg_args, log_path)

    result = {
        "output": str(args.out),
        "duration_seconds": round(duration, 2),
        "lines": len(lines),
        "lines_with_manual_time": sum(1 for l in lines if l["time"] is not None),
        "resolution": f"{w}x{h}",
        "font_used": style["font"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    if not args.keep_work:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
