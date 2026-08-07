# Background Removal (Pure PIL — No Numpy, No Torch, No rembg)

Remove photo backgrounds and composite onto paper textures using only PIL built-ins. Works on Termux ARM64 where numpy/onnxruntime aren't available.

## Technique: Edge Detection + Flood Fill

```python
from PIL import Image, ImageDraw, ImageFilter

def remove_background(img_path, threshold=25):
    """Returns (RGBA_cutout, binary_mask) — no numpy required."""
    img = Image.open(img_path).convert("RGB")
    w, h = img.size

    # 1. Edge detection
    gray = img.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    for _ in range(2):                     # dilate edges
        edges = edges.filter(ImageFilter.MaxFilter(3))
    edge_mask = edges.point(lambda x: 0 if x > threshold else 255)  # invert: edges=black, rest=white

    # 2. Flood fill from corners to find background
    filled = edge_mask.copy()
    for cx, cy in [(0,0), (w-1,0), (0,h-1), (w-1,h-1)]:
        try: ImageDraw.floodfill(filled, (cx, cy), 0, thresh=50)
        except: pass

    # 3. Foreground mask (white)
    mask = filled.point(lambda x: 255 if x == 255 else 0)
    mask = mask.filter(ImageFilter.SMOOTH_MORE).filter(ImageFilter.SMOOTH_MORE)

    # 4. Apply alpha
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    return rgba, mask
```

## How It Works

| Step | What | Why |
|------|------|-----|
| 1 | Find edges via `FIND_EDGES` | Background is usually plain/smooth → few edges |
| 2 | Dilate edges with `MaxFilter(3,2x)` | Thicken edges to close gaps in the boundary |
| 3 | Threshold (invert) | Edges = black (block flood fill), sky = white (pass flood fill) |
| 4 | Flood fill from 4 corners | Background gets filled black; foreground stays white |
| 5 | Invert + smooth | White = foreground, black = background. Smooth softens the cut |
| 6 | Apply as alpha channel | Composite anywhere with `img.paste(cutout, (x,y), cutout)` |

## Composite onto Paper Background

```python
# Pre-compute once per image
cutout, mask = remove_background("chicken.jpg")
cutout = cutout.resize((350, 350), Image.LANCZOS)   # smaller for collage

# In render loop, place on paper:
paper = Image.new("RGB", (540, 960), (245, 240, 230))
ox, oy = random.randint(-10, 10), random.randint(-10, 10)  # collage offset
paper.paste(cutout, (W - 220 + ox, H//2 - 80 + oy), cutout)
```

## Limitations

| Issue | Mitigation |
|-------|-----------|
| Subject touches image edge | Flood fill from corner fills it — reduce threshold or add padding |
| Busy/patterned background | Edge detection creates many edges; increase `threshold` to 40+ |
| Fine hairs / fur | PIL edge detection misses fine detail; results in blocky cutout |
| Subject too similar to background | Low contrast → edge disappears; try increasing `threshold` to 15 |

## Performance

- Tested on chicken photos: 10 images processed in ~3s total on Samsung A245F
- Works on any PIL-compatible image format
- No GPU, no model download, no numpy
- Pre-compute cutouts once, reuse in render loop

## When to Use vs Alternatives

| Use Case | Best Tool |
|----------|-----------|
| No numpy/nn available (Termux) | Edge detection + flood fill ✅ |
| Simple objects on plain bg | Edge detection + flood fill ✅ |
| Subject keeps losing parts (fluffy/furry) | **Oval/feathered mask** (see below) |
| Complex objects / fine details | rembg (if installable) or SAM |
| Video frames | This is per-image; not realtime |

## Fallback: Oval/Feathered Mask

When edge detection loses too much subject (e.g., fluffy chicken feathers, fine animal fur), use a generous oval mask instead. The subject stays 100% intact and the soft edges blend into paper backgrounds naturally.

```python
from PIL import Image, ImageDraw, ImageFilter

def oval_cutout(img_path, size=(350, 350)):
    """Oval mask — keeps ALL subject, smooth edges, sticker/collage aesthetic"""
    img = Image.open(img_path).convert("RGB").resize(size, Image.LANCZOS)
    w, h = size
    margin = 15
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([margin, margin, w-margin, h-margin], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=8))  # soft edge
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    return rgba
```

**When to use oval:**
- Subject is central and cropped tightly (headshot, portrait)
- Edge detection cuts off subject parts (check with `check.jpg`)
- The paper collage style accepts "sticker" aesthetics
- The original photo background is busy/patterned

**When edge detection is better:**
- Subject has clear silhouette against plain background
- You need the full body/object shape (not cropped)
- Subject is far from image edges
