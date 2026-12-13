# -*- coding: utf-8 -*-
"""Xoa cac mang TRANG BAO KIN lon con sot trong PNG da tach nen (sau cut_boundary.py).

Van de: flood-fill tu bien giu lai trang ben trong doi tuong (dung cho hoa van
giay cat), nhung mang trang lon bi bao kin giua chan nhan vat / giua la tien
canh / giua den long se thanh mang giay trang tho, tham chi che ca canh.
Cach nay: tim thanh phan lien thong cua pixel gan-trang (RGB > 235, alpha > 0)
KHONG cham bien anh; thanh phan nao lon hon MIN_AREA (mac dinh 1800 px) thi
xoa alpha. Hoa van trang nho (< 1800 px) duoc giu nguyen.

CANH BAO: chay CHON LOC tung file va soi lai bang mat. Nhan vat mac ao trang
(vd Ong But) co mang trang lon that -> KHONG chay len file do, se thung ao.
Vi du Tam Cam v2 da xoa: tien canh canh 6: 45.290px, NV canh 5: 14.108px,
tien canh den long canh 5: 10.703px, NV canh 1: 5.904px.

Dung: python clean_white.py [--min-area 1800] file1.png [file2.png ...]
Sua truc tiep file (nen copy sang thu muc lam viec rieng truoc, vd v2/img/).
"""
import sys
from collections import deque
from PIL import Image, ImageFilter

MIN_AREA = 1800
THRESH = 235
args = sys.argv[1:]
if args[:1] == ["--min-area"]:
    MIN_AREA = int(args[1]); args = args[2:]

def clean(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()
    white = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and r > THRESH and g > THRESH and b > THRESH:
                white[y * w + x] = 1
    seen = bytearray(w * h)
    removed = 0
    for start in range(w * h):
        if not white[start] or seen[start]:
            continue
        comp = []
        touches_border = False
        q = deque([start]); seen[start] = 1
        while q:
            i = q.popleft(); comp.append(i)
            x, y = i % w, i // w
            if x == 0 or y == 0 or x == w - 1 or y == h - 1:
                touches_border = True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    j = ny * w + nx
                    if white[j] and not seen[j]:
                        seen[j] = 1; q.append(j)
        if not touches_border and len(comp) > MIN_AREA:
            for i in comp:
                x, y = i % w, i // w
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 0)
            removed += len(comp)
    alpha = im.split()[3].filter(ImageFilter.GaussianBlur(1.0))
    im.putalpha(alpha)
    im.save(path)
    print(f"  {path}: xoa {removed} px trang bao kin (> {MIN_AREA}px)")

for p in args:
    clean(p)
print("DONE")
