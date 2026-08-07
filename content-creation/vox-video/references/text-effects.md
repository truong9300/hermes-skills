# Text Effects (Cairo Engine)

## Title Zoom

Scale title text from 0.5× → 1.0× during first 20% of scene.

```python
# Calculate zoom factor
if sp < 0.2:
    zoom = 0.5 + 0.5 * (sp / 0.2)  # lerp from 0.5 to 1.0
else:
    zoom = 1.0

# Apply in Cairo
ctx.save()
ctx.translate(W//2, title_y)  # center point
ctx.scale(zoom, zoom)
ctx.set_font_size(30)
xb, yb, tw, th, xa, ya = ctx.text_extents(title)
ctx.move_to(-tw/2, th/2)  # centered at (0,0)
ctx.show_text(title)
ctx.restore()
```

Easing: linear (scale from 50% → 100% in 0.2s). Feels snappy and modern.

## Subtitle Slide-Up

Subtitles slide up from 20px below final position during first 30% of scene.

```python
slide_offset = int((1 - sp) * 20) if sp < 0.3 else 0

for li, line in enumerate(lines):
    ctx.move_to(center_x, base_y + li * line_height + slide_offset)
    ctx.show_text(line)
```

- `sp < 0.3`: text starts 20px low, returns to rest by sp=0.3
- Linear easing (no curve needed — subtle effect)
- Only affects FIRST subtitle appearance per scene

## Subtitle Fade

Subtitles fade alpha from 0→1 during first 3 seconds of each scene.

```python
fade = min(1, (sec - ss) * 3)  # 0.33s to reach full opacity
alpha = int(fade * 230)
```

- Faster than fly-in (0.33s vs 0.83s for image)
- Prevents text popping but doesn't lag behind speech

## Scene Number Circle

Number circle with subtle breathing animation:

```python
r = 30 + 3 * sin(sec * 2)  # radius oscillates 27-33px
ctx.arc(cx, cy, r, 0, 2*pi)
```

Syncs with progress bar — both use scene's accent color.
