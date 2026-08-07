# -*- coding: utf-8 -*-
"""Tach nen giay cat: chi xoa vung TRANG ket noi voi bien anh (flood-fill tu bien).
Giu nguyen phan trang ben trong doi tuong (lo thuong giay cat) -> manh giay DAC.
Dung: python cut_boundary.py [folder_img] [list_so_nv_tien]
"""
from PIL import Image, ImageFilter
from collections import deque
import os, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\BAO\giay-cat\img"
NUMS = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [2, 5, 8, 11, 14, 3, 6, 9, 12, 15]
THRESH = 235

def flood_remove_background(path, out_path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    white = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r > THRESH and g > THRESH and b > THRESH:
                white[y * w + x] = 1
    bg = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if white[y * w + x] and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if white[y * w + x] and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h:
                i = ny * w + nx
                if white[i] and not bg[i]:
                    bg[i] = 1
                    q.append((nx, ny))
    rgba = im.convert("RGBA")
    rp = rgba.load()
    for y in range(h):
        for x in range(w):
            if bg[y * w + x]:
                r, g, b, a = rp[x, y]
                rp[x, y] = (r, g, b, 0)
    alpha = rgba.split()[3].filter(ImageFilter.GaussianBlur(1.0))
    rgba.putalpha(alpha)
    rgba.save(out_path)
    print(f"  {os.path.basename(path)} -> xoa {sum(bg)//1024}K px nen")

for n in NUMS:
    flood_remove_background(os.path.join(BASE, f"{n:02d}.jfif"),
                            os.path.join(BASE, f"{n:02d}.png"))
print("DONE")
