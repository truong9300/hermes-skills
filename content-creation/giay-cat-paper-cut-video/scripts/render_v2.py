# -*- coding: utf-8 -*-
"""Render phim giay cat 2.5D parallax v2 (PIL tung frame -> pipe ffmpeg).
Giong rieng nhan vat, chuyen dong giay treo bob/sway stop-motion, phu de the giay,
hat bay theo canh, SFX tong hop, nhac ngu cung + ducking, the mo dau/ket, crossfade.

CAU TRUC PROJECT (script dat trong <project>/v2/, chay tu do):
  <project>/img/NN.jfif        anh nen/NV/tien canh goc (NN = 01..3*N_SCENES)
  <project>/v2/img/NN.png      PNG NV + tien canh da tach nen + lam sach trang
  <project>/v2/voice/meta.json + sNN_*.mp3   (make_voices.py sinh)
  <project>/output/<OUTPUT_NAME>
Thu tu anh moi canh: nen=3i+1, nhan vat=3i+2, tien canh=3i+3 (i tu 0).
Truyen moi: sua khoi CONFIG ben duoi (tieu de, hieu ung tung canh, SFX, layout).
"""
# ================= CONFIG (sua cho truyen moi) =================
TITLE_TEXT = "TẤM CÁM"                  # the mo dau
TITLE_SUB = "Truyện cổ tích giấy cắt"
END_TEXT = "HẾT"
END_SUB = "Tấm Cám — phim giấy cắt"
OUTPUT_NAME = "tam-cam-giay-cat-v2.mp4"
# Hieu ung dac biet theo chi so canh (0-based):
#   "glow_fade"  = nhan vat hien dan + hao quang (than tien)
#   "jump_fg"    = tien canh nhay nhip (ca bong)
#   "sway_fg_top"= tien canh treo dinh dung dua + ha bao hoa (den long hoi)
SCENE_EFFECTS = {2: "glow_fade", 3: "jump_fg", 4: "sway_fg_top"}
# Hat bay moi canh (lap lai neu it hon so canh): petal/leaf/spark/bubble/confetti
PARTICLES = [("petal", 16), ("leaf", 14), ("spark", 34),
             ("bubble", 20), ("confetti", 30), ("petal", 30)]
# SFX theo chi so canh (0-based)
SFX_WATER = [0, 1, 3]     # nuoc ao/gieng
SFX_BIRDS = [0, 3, 5]     # chim hot
SFX_BELLS = [2]           # chuong gio (canh than tien)
SFX_DRUMS = [4]           # trong hoi
# Mau chip ten nguoi noi trong phu de (them nhan vat moi vao day)
LABEL_COLOR = {"Cám": (46, 139, 87), "Tấm": (178, 84, 52),
               "Bụt": (190, 150, 40), "Vua": (176, 128, 20)}
# ===============================================================
import json, math, os, random, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(BASE, "v2")
W, H, FPS = 1920, 1080, 30
TITLE_D, END_D = 2.6, 2.4
LEAD, GAP, TAIL = 0.7, 0.45, 1.7
# (nv_w, nv_x, nv_drift, fg_w, fg_x, fg_drift, fg_y_mode) cho 1920x1080
LAYOUT_DEFAULT = (1470, 135, 75, 1140, 750, -105, "bot")
LAYOUT_OVERRIDE = {  # vi du Tam Cam: canh ca bong NV nho hon, canh hoi tien canh treo dinh
    3: (1350, 90, 75, 1140, 750, -105, "bot"),
    4: (1470, 135, 60, 1900, -10, -50, "top"),
    5: (1575, 90, 60, 1140, 750, -105, "bot"),
}
FONT_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

meta = json.load(open(os.path.join(V2, "voice", "meta.json")))
for _m in meta:  # file voice co the la duong tuong doi so voi v2/
    if not os.path.isabs(_m["file"]):
        _m["file"] = os.path.join(V2, _m["file"])
N_SCENES = max(m["scene"] for m in meta)
NEN = [3 * i + 1 for i in range(N_SCENES)]
NV = [3 * i + 2 for i in range(N_SCENES)]
TIEN = [3 * i + 3 for i in range(N_SCENES)]
LAYOUT = [LAYOUT_OVERRIDE.get(i, LAYOUT_DEFAULT) for i in range(N_SCENES)]
# ---- timeline ----
scenes = []
tcur = TITLE_D
for s in range(1, N_SCENES + 1):
    segs = [m for m in meta if m["scene"] == s]
    dur = LEAD + sum(m["dur"] for m in segs) + GAP * (len(segs) - 1) + TAIL
    tt = tcur + LEAD
    for m in segs:
        m["start"] = tt; tt += m["dur"] + GAP
    scenes.append({"scene": s, "start": tcur, "dur": dur, "segs": segs})
    tcur += dur
END_START = tcur
TOTAL = END_START + END_D
print(f"Tong {TOTAL:.1f}s | canh: {[round(s['dur'],1) for s in scenes]}", flush=True)
json.dump({"total": TOTAL, "title": TITLE_D, "end_start": END_START,
           "scenes": [{k: v for k, v in s.items() if k != 'segs'} for s in scenes],
           "segs": meta}, open(os.path.join(V2, "timeline.json"), "w"), ensure_ascii=False)

# ---- subtitle cards ----
def torn_poly(x0, y0, x1, y1, seed, amp=5, step=46):
    rng = random.Random(seed); pts = []
    x = x0
    while x < x1: pts.append((x, y0 + rng.uniform(-amp, amp))); x += step
    pts.append((x1, y0)); y = y0
    while y < y1: pts.append((x1 + rng.uniform(-amp, amp), y)); y += step
    pts.append((x1, y1)); x = x1
    while x > x0: pts.append((x, y1 + rng.uniform(-amp, amp))); x -= step
    pts.append((x0, y1)); y = y1
    while y > y0: pts.append((x0 + rng.uniform(-amp, amp), y)); y -= step
    return pts

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def sub_card(m):
    img = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_B, 45)
    label = m["label"]
    text = m["text"]
    maxw = 1480 if label else 1600
    lines = wrap(d, text, font, maxw)[:2]
    tw = max(d.textlength(l, font=font) for l in lines)
    chip_w = 150 if label else 0
    card_w = int(tw + chip_w + 110); card_h = 78 if len(lines) == 1 else 138
    x0 = (W - card_w) // 2; y0 = 230 - card_h - 18
    shadow = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon(torn_poly(x0 + 6, y0 + 8, x0 + card_w + 6, y0 + card_h + 8, m["i"] + 7),
                                   fill=(40, 25, 10, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(img)
    d.polygon(torn_poly(x0, y0, x0 + card_w, y0 + card_h, m["i"] + 7), fill=(252, 246, 226, 238),
              outline=(196, 160, 105, 255), width=3)
    for tx in (x0 + 40, x0 + card_w - 130):  # bang dinh
        d.polygon([(tx, y0 - 12), (tx + 90, y0 - 16), (tx + 96, y0 + 14), (tx + 6, y0 + 18)],
                  fill=(240, 205, 130, 165))
    tx = x0 + 55
    if label:
        d.rounded_rectangle([tx, y0 + card_h // 2 - 30, tx + 128, y0 + card_h // 2 + 30], 16,
                            fill=LABEL_COLOR.get(label, (120, 90, 60)) + (255,))
        lf = ImageFont.truetype(FONT_B, 40)
        lw = d.textlength(label, font=lf)
        d.text((tx + 64 - lw / 2, y0 + card_h // 2 - 27), label, font=lf, fill=(255, 252, 240, 255))
        tx += chip_w
    ty = y0 + (card_h - len(lines) * 58) // 2 + 2
    for l in lines:
        d.text((tx, ty), l, font=font, fill=(74, 48, 28, 255)); ty += 58
    return img

for m in meta:
    m["card"] = sub_card(m)

# ---- layers ----
def load_bg(n):
    im = Image.open(os.path.join(BASE, "img", f"{n:02d}.jfif")).convert("RGB")
    return im.resize((2304, 1286), Image.LANCZOS)

def load_layer(n, w):
    im = Image.open(os.path.join(V2, "img", f"{n:02d}.png")).convert("RGBA")
    h = int(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)

bgs = [load_bg(n) for n in NEN]
nvs, fgs = [], []
for i in range(N_SCENES):
    nv = load_layer(NV[i], LAYOUT[i][0])
    pad = Image.new("RGBA", (nv.width + 120, nv.height + 80), (0, 0, 0, 0))
    pad.alpha_composite(nv, (60, 80)); nvs.append(pad)
    fg = load_layer(TIEN[i], LAYOUT[i][3])
    if SCENE_EFFECTS.get(i) == "sway_fg_top":  # ha bao hoa + mo nhe de nhan vat noi
        alpha0 = fg.split()[3]
        rgb = ImageEnhance.Color(fg.convert("RGB")).enhance(0.68)
        rgb = ImageEnhance.Brightness(rgb).enhance(0.94)
        fg = rgb.convert("RGBA"); fg.putalpha(alpha0.point(lambda a: int(a * 0.92)))
        padf = Image.new("RGBA", (fg.width + 80, fg.height + 40), (0, 0, 0, 0))
        padf.alpha_composite(fg, (40, 0)); fg = padf
    fgs.append(fg)

# glow sprite canh 3
glow = Image.new("RGBA", (760, 760), (0, 0, 0, 0))
gd = np.zeros((760, 760, 4), np.uint8)
yy, xx = np.mgrid[0:760, 0:760]
r = np.sqrt((xx - 380) ** 2 + (yy - 380) ** 2) / 380
gd[..., 0], gd[..., 1], gd[..., 2] = 255, 214, 110
gd[..., 3] = (np.clip(1 - r, 0, 1) ** 2 * 150).astype(np.uint8)
glow = Image.fromarray(gd)

def bg_frame(i, p):
    """p: 0..1 tien trinh canh; chuyen dong nen da dang tung canh"""
    big = bgs[i]
    k = i % 6  # 6 kieu chuyen dong nen xoay vong: zoom vao/ra, pan trai/phai...
    if k == 0:   z, cx, cy = 1.00 + 0.07 * p, 0, 0
    elif k == 1: z, cx, cy = 1.06, -70 + 140 * p, 0
    elif k == 2: z, cx, cy = 1.09 - 0.08 * p, 0, -20 + 30 * p
    elif k == 3: z, cx, cy = 1.06, 70 - 140 * p, 10
    elif k == 4: z, cx, cy = 1.02 + 0.06 * p, 0, 40 - 70 * p
    else:        z, cx, cy = 1.08 - 0.07 * p, -40 + 70 * p, 0
    cw, ch = int(2304 / z), int(1286 / z)
    x0 = int((2304 - cw) / 2 + cx); y0 = int((1286 - ch) / 2 + cy)
    x0 = max(0, min(2304 - cw, x0)); y0 = max(0, min(1286 - ch, y0))
    return big.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR).convert("RGBA")

# particles per scene: (kind, count, color set)
PART = [PARTICLES[i % len(PARTICLES)] for i in range(N_SCENES)]
def particles(draw_img, i, tq, dur):
    kind, count = PART[i]
    rng = random.Random(100 + i)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(count):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        sp, ph, sz = rng.uniform(14, 42), rng.uniform(0, 6.28), rng.uniform(5, 13)
        if kind == "spark":
            x = x0 + 26 * math.sin(tq * 0.9 + ph); y = (y0 - tq * sp * 1.6) % H
            a = int(90 + 80 * (0.5 + 0.5 * math.sin(tq * 3 + ph * 3)))
            d.ellipse([x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2], fill=(255, 220, 130, a))
            d.line([x - sz, y, x + sz, y], fill=(255, 230, 160, a // 2), width=2)
            d.line([x, y - sz, x, y + sz], fill=(255, 230, 160, a // 2), width=2)
        elif kind == "bubble":
            x = x0 + 18 * math.sin(tq * 1.4 + ph); y = H - ((H - y0 + tq * sp * 2.2) % H)
            d.ellipse([x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2],
                      outline=(220, 245, 255, 130), width=2)
        else:
            x = (x0 + tq * sp * 0.8 + 40 * math.sin(tq * 1.1 + ph)) % (W + 60) - 30
            y = (y0 + tq * sp) % (H + 40) - 20
            cols = {"petal": [(244, 160, 185), (250, 195, 210), (238, 140, 170)],
                    "leaf": [(120, 180, 90), (90, 160, 80), (150, 200, 110)],
                    "confetti": [(240, 90, 90), (250, 200, 80), (90, 200, 220), (150, 220, 130)]}[kind]
            c = cols[k % len(cols)]
            ang = tq * 1.6 + ph
            dx, dy = math.cos(ang) * sz, math.sin(ang) * sz * 0.55
            d.polygon([(x - dx, y - dy), (x + dy * 0.6, y - dx * 0.6), (x + dx, y + dy),
                       (x - dy * 0.6, y + dx * 0.6)], fill=c + (105,))
    draw_img.alpha_composite(ov)

def title_card(kind):
    src = bgs[0] if kind == "title" else bgs[-1]
    im = src.resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.72).convert("RGBA")
    d = ImageDraw.Draw(im)
    bw, bh = 1180, 430 if kind == "title" else 360
    x0, y0 = (W - bw) // 2, (H - bh) // 2 - 30
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(torn_poly(x0 + 8, y0 + 12, x0 + bw + 8, y0 + bh + 12, 42, 7, 60),
                               fill=(30, 18, 8, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    d.polygon(torn_poly(x0, y0, x0 + bw, y0 + bh, 42, 7, 60), fill=(252, 246, 226, 245),
              outline=(190, 150, 95, 255), width=4)
    for tx in (x0 + 70, x0 + bw - 200):
        d.polygon([(tx, y0 - 18), (tx + 130, y0 - 24), (tx + 138, y0 + 22), (tx + 8, y0 + 28)],
                  fill=(240, 205, 130, 170))
    big = TITLE_TEXT if kind == "title" else END_TEXT
    f1 = ImageFont.truetype(FONT_SERIF, 168 if kind == "title" else 150)
    tw = d.textlength(big, font=f1)
    d.text(((W - tw) / 2, y0 + 62), big, font=f1, fill=(122, 62, 30, 255))
    sub = TITLE_SUB if kind == "title" else END_SUB
    f2 = ImageFont.truetype(FONT_R, 52)
    tw2 = d.textlength(sub, font=f2)
    d.text(((W - tw2) / 2, y0 + bh - 118), sub, font=f2, fill=(110, 80, 50, 255))
    for k in range(9):  # hoa sen nho trang tri
        cx = W // 2 - 200 + k * 50; cy = y0 + bh - 158
        d.ellipse([cx - 13, cy - 8, cx + 13, cy + 8], fill=(232, 130, 165, 220))
    return im

title_img, end_img = title_card("title"), title_card("end")

def zoom_still(img, p, z0=1.0, z1=1.05):
    z = z0 + (z1 - z0) * p
    cw, ch = int(W / z), int(H / z)
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)

def scene_frame(i, tloc, dur):
    p = tloc / dur
    tq = math.floor(tloc * 10) / 10  # stop-motion giay 10fps
    frame = bg_frame(i, p)
    nvw, nvx, nvdrift, fgw, fgx, fgdrift, fgmode = LAYOUT[i]
    nv = nvs[i]
    if SCENE_EFFECTS.get(i) == "glow_fade":  # hien dan + hao quang
        glow_a = 0.55 + 0.3 * math.sin(tq * 2.4)
        g = glow.resize((820, 820), Image.BILINEAR)
        g.putalpha(g.split()[3].point(lambda a: int(a * glow_a)))
        frame.alpha_composite(g, (1080, 90))
    bob = 7 * math.sin(2 * math.pi * tq / 2.6 + i)
    sway = 0.45 * math.sin(2 * math.pi * tq / 3.4 + i * 1.3)
    nv_r = nv.rotate(sway, resample=Image.BILINEAR, center=(nv.width / 2, nv.height))
    if SCENE_EFFECTS.get(i) == "glow_fade" and tloc < 2.6:
        a = min(1.0, tloc / 2.2)
        nv_r.putalpha(nv_r.split()[3].point(lambda v: int(v * a)))
    frame.alpha_composite(nv_r, (int(nvx - 60 + nvdrift * p), int(H - nv.height - 9 + bob)))
    fg = fgs[i]
    fg_bob = 5 * math.sin(2 * math.pi * tq / 2.1 + 2)
    if SCENE_EFFECTS.get(i) == "jump_fg":  # tien canh nhay nhip
        fg_bob = -30 * abs(math.sin(math.pi * tq / 1.7))
    if SCENE_EFFECTS.get(i) == "sway_fg_top":  # tien canh treo dinh dung dua
        fg = fg.rotate(0.8 * math.sin(2 * math.pi * tq / 3.6), resample=Image.BILINEAR,
                       center=(fg.width / 2, 0))
        frame.alpha_composite(fg, (int(fgx - 40 + fgdrift * p), int(-6 + 4 * math.sin(tq * 1.7))))
    else:
        frame.alpha_composite(fg, (int(fgx + fgdrift * p), int(H - fg.height + 60 + fg_bob)))
    particles(frame, i, tq, dur)
    return frame

# ---- audio ----
SR = 44100
def decode_wav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1",
                        "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()

def build_audio():
    n = int(TOTAL * SR)
    voice = np.zeros(n, np.float32)
    for m in meta:
        x = decode_wav(m["file"]) * (1.25 if m["spk"] != "ke" else 1.12)
        s0 = int(m["start"] * SR)
        voice[s0:s0 + len(x)] += x[:max(0, n - s0)]
    # envelope thoai de ducking
    env = (np.abs(voice) > 0.004).astype(np.float32)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k, np.float32) / k, mode="same")
    env = np.clip(env * 2.2, 0, 1)
    # nhac ngu cung: pad + pluck, cao trao canh 5-6
    rng = np.random.default_rng(7)
    music = np.zeros(n, np.float32)
    scale = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 783.99]
    chords = [(0, 2, 4), (5, 2, 4), (3, 5, 0), (4, 0, 2)]
    bounds = [(0, scenes[0]["start"])] + [(s["start"], s["start"] + s["dur"]) for s in scenes] + [(END_START, TOTAL)]
    intensity = [0.7] + [0.75, 0.7, 0.85, 0.8] * ((N_SCENES + 3) // 4)
    intensity = intensity[:1 + N_SCENES] + [0.9]
    if N_SCENES >= 2:  # cao trao 2 canh cuoi
        intensity[-3], intensity[-2] = 1.25, 1.45
    tt = np.arange(n) / SR
    for bi, (a, b) in enumerate(bounds):
        inten = intensity[bi]
        t = a
        ci = 0
        while t < b - 0.1:
            chord = chords[ci % len(chords)]; ci += 1
            seg_d = 2.4
            s0, s1 = int(t * SR), min(n, int((t + seg_d + 0.6) * SR))
            seg_t = np.arange(s1 - s0) / SR
            pad_env = np.minimum(1, seg_t / 0.5) * np.exp(-seg_t / 2.6)
            for note in chord:
                f = scale[note] / 2
                music[s0:s1] += (0.055 * inten * pad_env *
                                 (np.sin(2 * np.pi * f * seg_t) + 0.4 * np.sin(4 * np.pi * f * seg_t))).astype(np.float32)
            # pluck giai dieu
            for j in range(3 if inten < 1.2 else 5):
                pt = t + 0.3 + j * (0.72 if inten < 1.2 else 0.46) + rng.uniform(-0.05, 0.05)
                if pt > b - 0.2: break
                f = scale[rng.integers(2, 9)]
                ps0, ps1 = int(pt * SR), min(n, int((pt + 1.1) * SR))
                pt_t = np.arange(ps1 - ps0) / SR
                music[ps0:ps1] += (0.085 * inten * np.exp(-pt_t * 3.2) *
                                   (np.sin(2 * np.pi * f * pt_t) + 0.35 * np.sin(4 * np.pi * f * pt_t))).astype(np.float32)
            t += seg_d
    # SFX
    sfx = np.zeros(n, np.float32)
    noise = rng.standard_normal(n).astype(np.float32)
    low = np.convolve(noise, np.ones(900, np.float32) / 900, mode="same") * 18
    for i in SFX_WATER:  # nuoc ao/gieng
        a, b = scenes[i]["start"], scenes[i]["start"] + scenes[i]["dur"]
        s0, s1 = int(a * SR), int(b * SR)
        lap = 0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * tt[s0:s1] + i)
        fade = np.minimum(1, np.arange(s1 - s0) / SR / 1.2) * np.minimum(1, (s1 - np.arange(s0, s1)) / SR / 1.2)
        sfx[s0:s1] += (low[s0:s1] * 0.05 * lap * fade).astype(np.float32)
    def chirp(t0, f0=2600):
        s0, s1 = int(t0 * SR), int((t0 + 0.32) * SR)
        x = np.arange(s1 - s0) / SR
        f = f0 + 900 * np.sin(2 * np.pi * 6 * x)
        ph = np.cumsum(f) / SR * 2 * np.pi
        sfx[s0:s1] += (0.045 * np.sin(ph) * np.sin(np.pi * x / 0.32) ** 2).astype(np.float32)
    for i in SFX_BIRDS:
        a = scenes[i]["start"]
        for k in range(5):
            chirp(a + 1 + k * 2.3 + rng.uniform(0, 0.8), rng.uniform(2300, 3200))
    def bell(t0, f, amp=0.09, dec=2.2):
        s0, s1 = int(t0 * SR), min(n, int((t0 + dec) * SR))
        x = np.arange(s1 - s0) / SR
        sfx[s0:s1] += (amp * np.exp(-x * 2.4) *
                       (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.76 * x))).astype(np.float32)
    for i in SFX_BELLS:  # chuong gio canh than tien
        a3 = scenes[i]["start"]
        for k, f in enumerate([1568, 2093, 2637, 2093, 3136]):
            bell(a3 + 0.4 + k * 0.38, f, 0.055)
        bell(a3 + scenes[i]["dur"] - 2.2, 2093, 0.045)
    for i in SFX_DRUMS:  # trong hoi
     a5, d5 = scenes[i]["start"], scenes[i]["dur"]
     bt = a5 + 0.3; beat = 0
     while bt < a5 + d5 - 0.4:
         s0, s1 = int(bt * SR), int((bt + 0.4) * SR)
         x = np.arange(s1 - s0) / SR
         amp = 0.16 if beat % 2 == 0 else 0.09
         sfx[s0:s1] += (amp * np.exp(-x * 9) * np.sin(2 * np.pi * (95 - 40 * x) * x)).astype(np.float32)
         if beat % 2 == 1:
             sfx[s0:s0 + int(0.09 * SR)] += (0.05 * np.exp(-np.arange(int(0.09 * SR)) / SR * 60) *
                                             noise[s0:s0 + int(0.09 * SR)]).astype(np.float32)
         bt += 0.52; beat += 1
    bell(scenes[-1]["start"] + 0.4, 1318, 0.08)
    bell(scenes[-1]["segs"][-1]["start"] - 0.15, 1760, 0.06)  # chuong doan thoai cuoi
    bell(END_START + 0.3, 1046, 0.07)
    # ducking + mix
    duck = 1 - 0.62 * env
    mix = voice + (music * 0.85 + sfx) * duck
    fade_in = np.minimum(1, tt / 0.8); fade_out = np.minimum(1, (TOTAL - tt) / 1.6)
    mix = mix * fade_in * fade_out
    peak = np.max(np.abs(mix)); mean_db = 20 * np.log10(np.sqrt(np.mean(mix ** 2)) + 1e-9)
    gain = min(10 ** ((-19 - mean_db) / 20), 10 ** (-1.3 / 20) / peak)
    mix = np.tanh(mix * gain * 1.05) * 0.89
    rms = np.sqrt(np.mean(mix ** 2)); pk = np.max(np.abs(mix))
    mix = mix * min(10 ** (-19 / 20) / rms, 10 ** (-1.3 / 20) / pk)
    print(f"audio peak {np.max(np.abs(mix)):.3f} rms {20*np.log10(np.sqrt(np.mean(mix**2))):.1f}dB", flush=True)
    stereo = np.stack([mix, mix], 1)
    path = os.path.join(V2, "audio_v2.wav")
    p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                        "-i", "-", "-c:a", "pcm_s16le", path], input=stereo.astype(np.float32).tobytes())
    return path

audio_path = build_audio()

# ---- render frames pipe ----
os.makedirs(os.path.join(BASE, "output"), exist_ok=True)
out = os.path.join(BASE, "output", OUTPUT_NAME)
proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio_path,
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                         "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
t0 = time.time(); prev_last = None; total_frames = int(TOTAL * FPS)
def emit(frame, fade_from=None, fade_p=1.0):
    global prev_last
    if fade_from is not None and fade_p < 1:
        frame = Image.blend(fade_from.convert("RGB"), frame.convert("RGB"), fade_p).convert("RGBA")
    prev_last = frame.copy()
    proc.stdin.write(frame.convert("RGB").tobytes())

# title
nf = int(TITLE_D * FPS)
for f in range(nf):
    p = f / nf
    fr = zoom_still(title_img, p)
    if p > 0.88: fr.putalpha(fr.split()[3].point(lambda a: int(a * (1 - (p - 0.88) / 0.12 * 0.25))))
    emit(fr)
print("title done", round(time.time() - t0), "s", flush=True)
for i, sc in enumerate(scenes):
    nf = int(sc["dur"] * FPS)
    fade_src = prev_last
    for f in range(nf):
        tloc = f / FPS
        fr = scene_frame(i, tloc, sc["dur"])
        # phu de theo doan thoai
        for m in sc["segs"]:
            s_loc, e_loc = m["start"] - sc["start"], m["start"] - sc["start"] + m["dur"] + 0.35
            if s_loc - 0.15 <= tloc <= e_loc:
                a = min(1.0, (tloc - s_loc + 0.15) / 0.3, (e_loc - tloc) / 0.3)
                card = m["card"]
                if a < 1:
                    card = card.copy()
                    card.putalpha(card.split()[3].point(lambda v: int(v * max(0, a))))
                fr.alpha_composite(card, (0, H - 230))
        emit(fr, fade_src if f < 15 else None, (f + 1) / 15)
    print(f"canh {i+1} done {round(time.time()-t0)}s", flush=True)
nf = int(END_D * FPS); fade_src = prev_last
for f in range(nf):
    emit(zoom_still(end_img, f / nf, 1.04, 1.0), fade_src if f < 15 else None, (f + 1) / 15)
proc.stdin.close(); proc.wait()
print("DONE", out, "render", round(time.time() - t0), "s")
