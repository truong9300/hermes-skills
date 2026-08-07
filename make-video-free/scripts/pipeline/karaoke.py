"""Karaoke subtitles — the word lights up as it is spoken.

The timings already exist: `align` matched every script word to the audio, so
this step is pure formatting. Nothing here guesses.

We emit ASS rather than drawing frames. libass does the highlighting inside
ffmpeg, which means one pass instead of a thousand PIL composites — a ten
minute video costs seconds, not minutes.

Two modes:
  highlight   the word flips colour the instant it is spoken (clearer for
              narration, which is what most channels want)
  fill        the colour sweeps across each word (classic karaoke bar)

Run after `align`:

    python run.py karaoke --slug roanoke      →  out/subs.ass

`render` picks up subs.ass automatically when karaoke.enabled is true.
"""
from __future__ import annotations

import re

from .common import Project, die, info, step

DEFAULTS = {
    "enabled": True,
    "mode": "highlight",          # highlight | fill
    "font": "DejaVu Sans",
    "size": 54,
    "bold": True,
    "base_color": "#FFFFFF",      # not yet spoken
    "highlight_color": "#E8A33D",  # spoken
    "outline_color": "#000000",
    "outline": 3.0,
    "shadow": 0.0,
    "box": False,                 # opaque band behind the text
    "margin_v": 90,
    "margin_h": 160,
    "max_words": 7,
    "max_seconds": 3.5,
    "min_seconds": 0.6,
    "uppercase": False,
}


def _ass_colour(hex_colour: str, alpha: int = 0) -> str:
    """#RRGGBB → &HAABBGGRR — ASS stores colour backwards."""
    h = hex_colour.lstrip("#")
    if len(h) != 6:
        die(f"colour must be #RRGGBB, got {hex_colour!r}")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def _ass_time(t: float) -> str:
    t = max(t, 0.0)
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def _escape(text: str) -> str:
    return (text.replace("\\", "\\\\").replace("{", "\\{")
                .replace("}", "\\}").replace("\n", " "))


# --------------------------------------------------------------------------
def _group(words: list[dict], cfg: dict) -> list[list[dict]]:
    """Break the word stream into cues at punctuation and length limits."""
    cues: list[list[dict]] = []
    buf: list[dict] = []
    for w in words:
        buf.append(w)
        span = buf[-1]["e"] - buf[0]["s"]
        ends_clause = w["w"][-1:] in ".!?,;:—–"
        full = len(buf) >= cfg["max_words"] or span >= cfg["max_seconds"]
        if full or (ends_clause and len(buf) >= 3 and span >= cfg["min_seconds"]):
            cues.append(buf)
            buf = []
    if buf:
        cues.append(buf)
    return cues


def _header(cfg: dict, w: int, h: int) -> str:
    # In ASS karaoke the text starts as SecondaryColour and becomes
    # PrimaryColour as it is sung — so Primary is the highlight.
    primary = _ass_colour(cfg["highlight_color"])
    secondary = _ass_colour(cfg["base_color"])
    outline = _ass_colour(cfg["outline_color"])
    back = _ass_colour(cfg["outline_color"], 0x60 if cfg["box"] else 0x00)
    border_style = 3 if cfg["box"] else 1
    bold = -1 if cfg["bold"] else 0
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kara,{cfg["font"]},{cfg["size"]},{primary},{secondary},{outline},{back},{bold},0,0,0,100,100,0,0,{border_style},{cfg["outline"]},{cfg["shadow"]},2,{cfg["margin_h"]},{cfg["margin_h"]},{cfg["margin_v"]},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, Effect, Text
"""


def _dialogue(cue: list[dict], cfg: dict) -> str:
    start, end = cue[0]["s"], cue[-1]["e"]
    tag = "kf" if cfg["mode"] == "fill" else "k"

    parts = []
    cursor = start
    for i, w in enumerate(cue):
        # Silence before a word belongs to that word, so the highlight does
        # not run ahead of the voice during a pause.
        last = i == len(cue) - 1
        stop = w["e"] if last else cue[i + 1]["s"]
        cs = max(1, int(round((stop - cursor) * 100)))
        cursor = stop
        text = _escape(w["w"])
        if cfg["uppercase"]:
            text = text.upper()
        parts.append(f"{{\\{tag}{cs}}}{text}")

    body = " ".join(parts)
    return (f"Dialogue: 0,{_ass_time(start)},{_ass_time(cursor)},Kara,,"
            f"0,0,0,,{body}")


# --------------------------------------------------------------------------
def build(project: Project) -> dict:
    step("KARAOKE — word-level subtitles")
    m = project.load()
    cfg = {**DEFAULTS, **(project.cfg.get("karaoke") or {})}

    words = m.get("words") or []
    if not words:
        die("No word timings in the manifest — run `align` first.\n"
            "(If you aligned with an older version, rerun it: word times are "
            "saved now.)")
    if cfg["mode"] not in ("highlight", "fill"):
        die(f'karaoke.mode must be highlight or fill, got {cfg["mode"]!r}')

    p = project.cfg["project"]
    cues = _group(words, cfg)
    lines = [_header(cfg, p["width"], p["height"])]
    lines += [_dialogue(c, cfg) for c in cues]

    project.out_dir.mkdir(parents=True, exist_ok=True)
    dst = project.out_dir / "subs.ass"
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")

    per_cue = [len(c) for c in cues]
    info(f"{len(cues)} cues, {len(words)} words "
         f"(avg {sum(per_cue) / len(per_cue):.1f} words/cue)")
    info(f'mode: {cfg["mode"]} · {cfg["base_color"]} → '
         f'{cfg["highlight_color"]}')
    info(f"written → {dst}")

    # A font libass cannot find silently falls back and ruins the layout.
    _warn_font(cfg["font"])
    return m


def _warn_font(name: str) -> None:
    import shutil
    import subprocess
    if not shutil.which("fc-list"):
        return
    res = subprocess.run(["fc-list", ":", "family"], capture_output=True,
                         text=True)
    families = {f.strip().lower()
                for line in res.stdout.splitlines()
                for f in line.split(",")}
    if name.lower() not in families:
        info(f'WARNING font "{name}" is not installed — libass will '
             "substitute one and the line width will shift")
