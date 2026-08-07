# Paper Cutout Collage Style (VOX)

Replicates the characteristic Vox video look using pure Pillow — no After Effects, no Higgsfield, no paid tools.

## Key Elements

| Element | Implementation |
|---------|---------------|
| Cream paper bg | `paper_texture()`: base cream + noise grain |
| Rough edges | `rough_rect()` / `rough_circle()`: polygon with `random.randint(-3,3)` per vertex tip |
| Cutout swatches | Colored convex hull polygons overlaid on the paper |
| Annotation arrows | `annotation_arrow()`: hand-drawn lines with triangle arrowhead |
| Warm palette | Red (200,70,60), Teal (50,150,160), Yellow (220,180,50), Navy (40,50,80) |
| Text on white strip | Paper-white rounded rect with dark text, colored outline |
| No photos | Entirely procedural — no Pexels images needed |

## Functions

```python
def paper_texture(size, grain=30):
    """Cream-colored paper with film grain noise"""
    img = Image.new("RGB", size, (245, 240, 230))
    noise = Image.effect_noise(size, grain).convert("RGB")
    noise = noise.point(lambda p: int(p * 0.08))
    return Image.blend(img, noise, 0.5)

def rough_rect(draw, x, y, w, h, color, seed=0):
    """Torn-paper rectangle via random vertex offsets"""
    random.seed(seed)
    points = []
    # top edge + bottom edge reversed
    for i in range(21):
        t = i / 20
        points.append((x + w*t + random.randint(-3,3), y + random.randint(-3,3)))
    for i in range(20, -1, -1):
        t = i / 20
        points.append((x + w*t + random.randint(-3,3), y + h + random.randint(-2,2)))
    draw.polygon(points, fill=color)

def annotation_arrow(draw, x1, y1, x2, y2, color):
    """Hand-drawn arrow with triangular head (no PIL arrow)"""
    draw.line([(x1,y1),(x2,y2)], fill=color, width=3)
    ang = math.atan2(y2-y1, x2-x1)
    for offset in [-0.4, 0.4]:
        hx = int(x2 - 10*math.cos(ang + offset))
        hy = int(y2 - 10*math.sin(ang + offset))
        draw.line([(x2,y2),(hx,hy)], fill=color, width=3)
```

## Scene Structure

```python
# [start_sec, end_sec, text, "TITLE ON SWATCH", color_index]
scenes = [
    (0, 4, "Viettel + Qualcomm hợp tác 6G", "VIETTEL", 0),
    (4, 8, "Cuộc gọi 6G đầu tiên năm 2029", "MỤC TIÊU 2029", 1),
]
```

Each scene:
1. Draws the paper background with grain
2. Adds 2-3 decorative colored circles (random position, alpha 40)
3. Draws a colored paper swatch at top with the title text
4. Draws a numbered paper circle (like a slide counter)
5. Optionally draws an annotation arrow pointing down
6. Draws the subtitle on a white paper strip with rough edges
7. Draws a colored progress bar

## Palette

```python
PAPER_BG    = (245, 240, 230)  # cream
PAPER_DARK  = (40, 35, 30)     # dark text
PAPER_RED   = (200, 70, 60)
PAPER_TEAL  = (50, 150, 160)
PAPER_YELLOW= (220, 180, 50)
PAPER_NAVY  = (40, 50, 80)
PAPER_GREEN = (80, 150, 70)
PAPER_ORANGE= (210, 130, 50)
```

## V2: Real Paper Textures from Pexels

For better visual quality than procedural grain, download actual paper textures from Pexels:

```python
PEXELS_KEY = "lotW8TmTEoCJJWfXlt95xjkKvVj5XTFzD6lji013D8mlohSaVkyhuT8h"
queries = ["paper texture beige", "torn paper collage", "colored paper background",
           "paper cutout colorful", "kraft paper texture", "cardboard texture",
           "scrapbook paper", "vintage paper texture"]
# download with orientation=portrait, add Referer + User-Agent headers
```

Then in the render loop, replace `paper_texture()` with the real photo:

```python
bg_idx = scene_index % len(paper_textures)
img = paper_textures[bg_idx].copy()  # pre-downloaded images
```

Combine with procedural collage shapes (`rough_circle`, `paper_strip`) for the best result.

## ⚠️ User Feedback: DO NOT use `collage_background()`
**Removed in V3.** The user found scattered decorative circles/strips "annoying" (nhảy loạn xạ gây khó chịu).  
The clean paper-cutout look should have:
- **One** focal-point circle per scene (numbered)
- **No** random scattered shapes
- **No** floating decorative blobs
- Only: paper texture bg + title swatch + circle focal point + subtitle strip + progress bar

## V2 Collage Functions

```python
def paper_circle(draw, cx, cy, r, color, alpha=255):
    \"\"\"Jagged-edge circle for focal point\"\"\"
    random.seed(int(cx + cy * 100))
    pts = []
    for a in range(0, 361, 15):
        rr = r + random.randint(-5, 5)
        pts.append((cx + math.cos(math.radians(a))*rr,
                     cy + math.sin(math.radians(a))*rr))
    draw.polygon(pts, fill=(*color, alpha))

def paper_strip(draw, x, y, w, h, color, alpha=200):
    \"\"\"Horizontal strip — for titles and subtitles\"\"\"
    random.seed(int(y))
    pts = [(x+random.randint(-3,3), y+random.randint(-3,3)),
           (x+w+random.randint(-3,3), y+random.randint(-3,3)),
           (x+w+random.randint(-3,3), y+h+random.randint(-3,3)),
           (x+random.randint(-3,3), y+h+random.randint(-3,3))]
    draw.polygon(pts, fill=(*color, alpha))

def rough_polygon(draw, points, color):
    \"\"\"Polygon with per-vertex random offset (general purpose)\"\"\"
    pts = [(x+random.randint(-4,4), y+random.randint(-4,4)) for x,y in points]
    if len(pts) >= 3: draw.polygon(pts, fill=color)

def draw_arrow(draw, x1, y1, x2, y2, color, width=3):
    \"\"\"Hand-drawn arrow — double line for organic feel\"\"\"
    for _ in range(2):  # double line = hand-drawn
        ox, oy = random.randint(-1,1), random.randint(-1,1)
        draw.line([(x1+ox, y1+oy), (x2+ox, y2+oy)], fill=color, width=width)
    ang = math.atan2(y2-y1, x2-x1)
    for side in [-0.5, 0.5]:
        hx = int(x2 - 12*math.cos(ang + side))
        hy = int(y2 - 12*math.sin(ang + side))
        draw.line([(x2, y2), (hx, hy)], fill=color, width=width)
```

## V2 Scene Layout

| Vertical zone | Content | Height anchor |
|--------------|---------|---------------|
| Top 8% | Paper strip + title (swatch) | H*0.08 |
| Left-center | Numbered circle focal point | H*0.25 |
| Middle | Annotation arrow pointing down | H*0.25 → H*0.40 |
| Bottom 30% | White paper strip + subtitle | H*0.68 |
| Bottom edge | Progress bar strip | H-35 |
| Full background | Decorated paper texture | Full canvas |

## Performance Notes

- `paper_texture()` with Image.effect_noise is slower than solid colors. Render at 540x960.
- 1315 frames of paper style: ~9-10 minutes on Samsung A245F (photo style: ~7 min)
- Output is larger (22MB vs 4MB for photo style) — noise reduces video compression
- V2 with Pexels textures is slightly faster than V1 procedural grain (no noise gen per frame)
- For faster renders, use **photo style** (Pexels real photos + kinetic typography) instead of paper cutout
