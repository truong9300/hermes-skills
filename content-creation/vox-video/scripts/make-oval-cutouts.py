#!/usr/bin/env python3
"""Generate oval cutouts for paper collage video.
Usage: python3 make-oval-cutouts.py [input_dir] [output_dir] [size]
Default: ./ga_bg → ./ga_oval 350"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter

def oval_cutout(img_path, size=350):
    """Create oval mask — keeps 100% of subject, smooth edges, sticker look"""
    img = Image.open(img_path).convert("RGB").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    m = int(size * 0.04)
    draw.ellipse([m, m, size-m, size-m], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=max(6, size//45)))
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    return rgba

in_dir = sys.argv[1] if len(sys.argv) > 1 else "ga_bg"
out_dir = sys.argv[2] if len(sys.argv) > 2 else "ga_oval"
size = int(sys.argv[3]) if len(sys.argv) > 3 else 350
os.makedirs(out_dir, exist_ok=True)

for f in sorted(os.listdir(in_dir)):
    if not f.endswith('.jpg'): continue
    path = os.path.join(in_dir, f)
    try:
        rgba = oval_cutout(path, size)
        name = f.replace(".jpg", ".png")
        rgba.save(os.path.join(out_dir, name))
        # Check on paper
        paper = Image.new("RGB", (size, size), (245, 240, 230))
        paper.paste(rgba, (0, 0), rgba)
        paper.save(os.path.join(out_dir, f.replace(".jpg", "_check.jpg")))
        print(f"✅ {f}")
    except Exception as e:
        print(f"❌ {f}: {e}")
print(f"Done. {len([f for f in os.listdir(out_dir) if f.endswith('.png')])} cutouts")
