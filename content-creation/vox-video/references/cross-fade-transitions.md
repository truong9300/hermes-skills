# Cross-Fade Image Transitions (Mid-Scene)

For videos with two background images per scene (Pexels + FLUX, photo + illustration). Smooth cross-fade at mid-point.

## Scene Format
Each scene has `img1_path` and `img2_path`. Scene progress `sp = 0→1`:
- sp 0.00-0.25: img1 visible with gentle zoom
- sp 0.25-0.50: cross-fade from img1 → img2  
- sp 0.50-1.00: img2 visible with gentle zoom

## Render Pattern
```python
# Phase 1: img1
if sp < 0.25:
    z1 = 1.0 + 0.02*math.sin(sec*0.3+scene_idx)
    ctx.set_source_surface(bg_cache[img1_path], 0, 0)
    ctx.paint()

# Phase 2: cross-fade
if 0.25 <= sp < 0.50:
    alpha = (sp-0.25)/0.25
    # Draw img1
    ctx.save(); ctx.set_source_surface(bg_cache[img1_path], 0, 0); ctx.paint(); ctx.restore()
    # Draw img2 with alpha
    ctx.save(); ctx.set_source_surface(bg_cache[img2_path], 0, 0); ctx.paint_with_alpha(alpha); ctx.restore()

# Phase 3: img2
if sp >= 0.50:
    z2 = 1.0 + 0.02*math.sin(sec*0.3+scene_idx+1)
    ctx.set_source_surface(bg_cache[img2_path], 0, 0)
    ctx.paint()
```

Each image gets its own `sin` phase offset so both breathe independently during cross-fade — more natural than hard cut.
