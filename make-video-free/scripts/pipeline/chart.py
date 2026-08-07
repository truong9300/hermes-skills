"""Animated charts as pipeline shots.

A chart segment is just a shot whose picture happens to be drawn instead of
generated. It reads its duration from the manifest like everything else, so
the animation lands on the narration by construction.

The rules baked in here:
  - axes are fixed from the full dataset before frame 1, so nothing rescales
    under the viewer
  - easing is easeInOutCubic, never linear
  - series are labelled at the end of the line; no legend
  - the running value counts up beside the endpoint
  - the finished chart holds for `hold_seconds` before the shot cuts

Frames are piped straight into ffmpeg as raw RGBA. No PNG files, no temp dir.

Spec, set as `"chart"` on a segment in manifest.json:

    {
      "type": "line",              # line | bar | bar_race
      "data": "data/gold.csv",     # path relative to the project folder
      "x": "year",                 # line only
      "series": ["gold", "sp500"], # line only; omit to use every other column
      "title": "Gold vs S&P 500",
      "y_label": "USD",
      "hold_seconds": 1.2,
      "value_format": "{:,.0f}",
      "annotations": [{"x": 2008, "text": "Lehman"}]
    }

For `bar`:   CSV columns name,value
For `bar_race`: CSV columns period,name,value  (long format)
"""
from __future__ import annotations

import csv
import subprocess
from pathlib import Path

from .common import Project, die, info, need_binary

THEME = {
    "bg": "#0E1218",
    "grid": "#1E2632",
    "text": "#E8EAED",
    "muted": "#8B95A5",
    "series": ["#E8A33D", "#4FA8C5", "#C4574A", "#7FA650", "#9B7EBD",
               "#D4886B", "#5E9E9E", "#B5744D"],
}


# --------------------------------------------------------------------------
def ease_in_out_cubic(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    if t < 0.5:
        return 4 * t * t * t
    return 1 - pow(-2 * t + 2, 3) / 2


def _read_csv(path: Path) -> list[dict]:
    if not path.exists():
        die(f"chart data not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def _num(v: str) -> float:
    v = (v or "").replace(",", "").replace("%", "").strip()
    try:
        return float(v)
    except ValueError:
        return float("nan")


# --------------------------------------------------------------------------
def _style_axes(ax, spec: dict, theme: dict) -> None:
    ax.set_facecolor(theme["bg"])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(theme["grid"])
        ax.spines[side].set_linewidth(1.2)
    ax.tick_params(colors=theme["muted"], labelsize=15, length=0, pad=10)
    ax.grid(axis="y", color=theme["grid"], linewidth=1, alpha=0.9)
    ax.set_axisbelow(True)
    if spec.get("title"):
        ax.set_title(spec["title"], color=theme["text"], fontsize=30,
                     pad=28, loc="left", fontweight="600")
    if spec.get("y_label"):
        ax.set_ylabel(spec["y_label"], color=theme["muted"], fontsize=15,
                      labelpad=14)


# --------------------------------------------------------------------------
def _frames_line(spec: dict, rows: list[dict], n_frames: int, hold: int,
                 fig, ax, theme: dict):
    xkey = spec.get("x") or list(rows[0].keys())[0]
    series = spec.get("series") or [k for k in rows[0] if k != xkey]
    xs = [_num(r[xkey]) for r in rows]
    data = {s: [_num(r[s]) for r in rows] for s in series}

    # Axes fixed from the whole dataset, before anything is drawn.
    ymin = min(min(v) for v in data.values())
    ymax = max(max(v) for v in data.values())
    pad = (ymax - ymin) * 0.15 or 1
    ax.set_xlim(min(xs), max(xs))
    ax.set_ylim(ymin - pad, ymax + pad)
    _style_axes(ax, spec, theme)
    fmt = spec.get("value_format", "{:,.0f}")

    lines, dots, labels = {}, {}, {}
    for i, s in enumerate(series):
        c = theme["series"][i % len(theme["series"])]
        lines[s], = ax.plot([], [], color=c, linewidth=3.2,
                            solid_capstyle="round")
        dots[s], = ax.plot([], [], "o", color=c, markersize=9)
        labels[s] = ax.text(0, 0, "", color=c, fontsize=17, fontweight="600",
                            va="center", ha="left")

    notes = []
    for a in spec.get("annotations", []):
        notes.append((_num(str(a["x"])), a["text"],
                      ax.axvline(_num(str(a["x"])), color=theme["muted"],
                                 linewidth=1, alpha=0, linestyle="--"),
                      ax.text(_num(str(a["x"])), ymax + pad * 0.45, a["text"],
                              color=theme["muted"], fontsize=14, alpha=0,
                              ha="center")))

    total = n_frames + hold
    for f in range(total):
        p = ease_in_out_cubic(min(f, n_frames) / max(n_frames - 1, 1))
        pos = p * (len(xs) - 1)
        i = int(pos)
        frac = pos - i
        cx = xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * frac

        for s in series:
            ys = data[s]
            cy = ys[i] + (ys[min(i + 1, len(ys) - 1)] - ys[i]) * frac
            lines[s].set_data(xs[:i + 1] + [cx], ys[:i + 1] + [cy])
            dots[s].set_data([cx], [cy])
            labels[s].set_position((cx, cy))
            labels[s].set_text(f"  {s}  {fmt.format(cy)}")

        for ax_v, text, vline, tlabel in notes:
            a = min(1.0, max(0.0, (cx - ax_v) / (abs(max(xs) - min(xs)) * 0.04)))
            vline.set_alpha(a * 0.6)
            tlabel.set_alpha(a)

        yield fig


def _frames_bar(spec: dict, rows: list[dict], n_frames: int, hold: int,
                fig, ax, theme: dict):
    names = [r.get("name") or list(r.values())[0] for r in rows]
    vals = [_num(r.get("value") or list(r.values())[1]) for r in rows]
    fmt = spec.get("value_format", "{:,.0f}")

    ax.set_xlim(0, max(vals) * 1.18)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.invert_yaxis()
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    _style_axes(ax, spec, theme)
    ax.grid(axis="x", color=theme["grid"], linewidth=1)
    ax.grid(axis="y", visible=False)

    bars = ax.barh(range(len(names)), [0] * len(names), height=0.62,
                   color=[theme["series"][i % len(theme["series"])]
                          for i in range(len(names))])
    texts = [ax.text(0, i, "", color=theme["text"], fontsize=17,
                     va="center", ha="left", fontweight="600")
             for i in range(len(names))]

    stagger = 0.30 / max(len(names), 1)
    total = n_frames + hold
    for f in range(total):
        base = min(f, n_frames) / max(n_frames - 1, 1)
        for i, (bar, v) in enumerate(zip(bars, vals)):
            local = (base - i * stagger) / max(1 - 0.30, 0.01)
            p = ease_in_out_cubic(local)
            bar.set_width(v * p)
            texts[i].set_position((v * p + max(vals) * 0.015, i))
            texts[i].set_text(fmt.format(v * p))
        yield fig


def _frames_bar_race(spec: dict, rows: list[dict], n_frames: int, hold: int,
                     fig, ax, theme: dict):
    periods, table = [], {}
    for r in rows:
        per = r["period"]
        if per not in table:
            table[per] = {}
            periods.append(per)
        table[per][r["name"]] = _num(r["value"])
    names = sorted({r["name"] for r in rows})
    top_n = int(spec.get("top_n", min(10, len(names))))
    fmt = spec.get("value_format", "{:,.0f}")
    colors = {n: theme["series"][i % len(theme["series"])]
              for i, n in enumerate(names)}

    ceiling = max(v for p in periods for v in table[p].values()) * 1.18
    ax.set_xlim(0, ceiling)
    ax.set_ylim(-0.6, top_n - 0.4)
    ax.invert_yaxis()
    ax.set_yticks([])
    _style_axes(ax, spec, theme)
    ax.grid(axis="x", color=theme["grid"], linewidth=1)
    ax.grid(axis="y", visible=False)

    clock = ax.text(0.985, 0.06, "", transform=ax.transAxes, ha="right",
                    color=theme["muted"], fontsize=44, fontweight="700",
                    alpha=0.55)

    total = n_frames + hold
    for f in range(total):
        p = ease_in_out_cubic(min(f, n_frames) / max(n_frames - 1, 1))
        pos = p * (len(periods) - 1)
        i = int(pos)
        frac = pos - i
        a, b = table[periods[i]], table[periods[min(i + 1, len(periods) - 1)]]
        cur = {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * frac
               for n in names}

        ranked = sorted(cur.items(), key=lambda kv: -kv[1])[:top_n]
        for artist in list(ax.patches):
            artist.remove()
        for t in [t for t in ax.texts if t is not clock
                  and t is not ax.title]:
            t.remove()

        for row, (name, val) in enumerate(ranked):
            ax.barh(row, val, height=0.62, color=colors[name])
            ax.text(val - ceiling * 0.012, row, name, color="#0E1218",
                    fontsize=16, va="center", ha="right", fontweight="700")
            ax.text(val + ceiling * 0.012, row, fmt.format(val),
                    color=theme["text"], fontsize=16, va="center", ha="left")
        clock.set_text(str(periods[i]))
        yield fig


BUILDERS = {"line": _frames_line, "bar": _frames_bar,
            "bar_race": _frames_bar_race}


# --------------------------------------------------------------------------
def render_chart(spec: dict, out: Path, duration: float,
                 fps: int, w: int, h: int, base_dir: Path,
                 theme: dict | None = None, led_path=None) -> None:
    """Render one chart animation to `out` as an mp4 of exactly `duration`."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        die("pip install matplotlib")

    theme = {**THEME, **(spec.get("theme") or {}), **(theme or {})}
    kind = spec.get("type", "line")
    if kind not in BUILDERS:
        die(f"unknown chart type: {kind}")

    rows = _read_csv(base_dir / spec["data"])
    if not rows:
        die(f'chart data is empty: {spec["data"]}')

    hold = int(round(float(spec.get("hold_seconds", 1.2)) * fps))
    n_frames = max(2, int(round(duration * fps)) - hold)

    dpi = 100
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi,
                     facecolor=theme["bg"])
    ax = fig.add_axes([0.09, 0.12, 0.84, 0.76])

    need_binary("ffmpeg")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
           "-r", str(fps), "-i", "-"]
    if led_path:
        cmd += ["-i", str(led_path), "-filter_complex",
                "[0:v][1:v]overlay=0:0:eof_action=pass:format=auto[v]",
                "-map", "[v]"]
    cmd += ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    try:
        for _ in BUILDERS[kind](spec, rows, n_frames, hold, fig, ax, theme):
            fig.canvas.draw()
            proc.stdin.write(fig.canvas.buffer_rgba())
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()
        plt.close(fig)

    if proc.returncode != 0 or not out.exists():
        die(f"ffmpeg failed writing {out}")


def render_segment(seg: dict, project: Project, led_path=None) -> Path:
    p = project.cfg["project"]
    dst = project.clips_dir / f'clip_{seg["idx"]:04d}.mp4'
    info(f'chart shot {seg["idx"]} ({seg["chart"].get("type", "line")})')
    from . import led as _led
    render_chart(seg["chart"], dst, float(seg["duration"]),
                 p["fps"], p["width"], p["height"], project.dir,
                 project.cfg.get("chart_theme"),
                 led_path if _led.wanted(seg, project) else None)
    return dst
