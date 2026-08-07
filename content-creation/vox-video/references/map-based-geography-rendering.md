# Cairo Map Rendering for Geography Videos

## When to use

Creating a Geography Facts video (country facts, US states, borders, maps) using Cairo vector graphics.

## Simplified US Outline

A simplified continental US outline can be drawn as a polygon with ~40 normalized (0-1) coordinate pairs, then scaled to the render resolution:

```python
us_outline = [
    (0.05,0.45),(0.08,0.35),(0.12,0.30),(0.18,0.28),(0.22,0.25),(0.28,0.22),(0.32,0.20),
    (0.38,0.18),(0.42,0.16),(0.48,0.15),(0.52,0.14),(0.58,0.15),(0.62,0.17),(0.68,0.18),
    (0.72,0.20),(0.78,0.22),(0.82,0.25),(0.86,0.28),(0.90,0.30),(0.92,0.35),(0.95,0.45),
    (0.95,0.50),(0.92,0.55),(0.90,0.58),(0.85,0.60),(0.80,0.62),(0.75,0.65),(0.70,0.68),
    (0.65,0.70),(0.60,0.72),(0.55,0.73),(0.50,0.72),(0.45,0.70),(0.40,0.68),(0.35,0.65),
    (0.30,0.62),(0.25,0.60),(0.20,0.58),(0.15,0.55),(0.10,0.52),(0.05,0.50),
]

# Render
map_x, map_y, map_w, map_h = 30, 80, 580, 400
pts = [(map_x + x*map_w, map_y + y*map_h) for x, y in us_outline]
ctx.move_to(*pts[0])
for pt in pts[1:]: ctx.line_to(*pt)
ctx.close_path()
ctx.set_source_rgba(0.10, 0.15, 0.28, 0.5)
ctx.fill()
ctx.set_source_rgba(0.40, 0.42, 0.48, 0.3)
ctx.set_line_width(2)
ctx.stroke()
```

## Location Markers

Each state/country has a normalized center coordinate (0-1 range) that gets scaled to the map area:

```python
state_locations = {
    "Franklin": (0.40, 0.58),
    "Jefferson": (0.60, 0.40),
    "Deseret": (0.55, 0.38),
}
```

Render as a pulsing circle marker:

```python
px, py = map_x + sx * map_w, map_y + sy * map_h
pulse = 1 + 0.15 * math.sin(sec * 3)
ctx.set_source_rgba(*color, 0.25 * alpha)
ctx.arc(px, py, 20 * pulse, 0, 2 * math.pi)
ctx.fill()
ctx.set_source_rgba(*color, 0.7 * alpha)
ctx.arc(px, py, 12, 0, 2 * math.pi)
ctx.fill()
ctx.set_source_rgba(1, 1, 1, alpha)
ctx.move_to(px - 5, py + 5)
ctx.show_text(str(scene_idx))
```

## Layout: 60/40 Split

| Region | Content | Width |
|--------|---------|:-----:|
| Left 60% | US map outline + location markers | 580px |
| Right 40% | State name + years + description + fun fact | 350px |

## Scene Timing

For a 194-second video with 10 states:
```python
per_scene = (DURATION - 5) / 10  # ~19s per state
for i, state in enumerate(states):
    t_start = i * per_scene
    t_end = (i+1) * per_scene
```

## Color Coding Per State

```python
colors = [(0.25,0.55,0.85), (0.85,0.30,0.30), (0.85,0.60,0.20),
          (0.20,0.70,0.35), (0.90,0.40,0.25), (0.20,0.50,0.80),
          (0.80,0.20,0.40), (0.60,0.70,0.30), (0.20,0.75,0.60), (0.70,0.35,0.50)]
```

## Performance Notes

- 5846 frames (194s × 30fps) takes ~8 min to render on VPS (1 core x86_64)
- **Critical: kill existing ffmpeg processes** before starting a new stitch on 1-core VPS:
  Multiple ffmpeg processes competing for the same CPU will multiply runtime 3-5x
  ```bash
  pkill -9 ffmpeg; sleep 1; ffmpeg ...
  ```

## Winning Channels

| Channel | Subs | Total Views | View:Sub |
|---------|:----:|:-----------:|:--------:|
| GeoMap Unveiled | 40.3K | 7.5M | 186:1 |
| Wascemal | 69.8K | 77.6M | 1,112:1 |
| Asamations | 46.8K | 44.4M | 949:1 |
