#!/usr/bin/env python3
"""VOX Video Render Template — copy this per project, then customize sentences + background mapping"""
import os, subprocess, math, time
from PIL import Image, ImageDraw, ImageFont

# ===== CONFIG =====
W, H = 540, 960            # render at half-res, ffmpeg upscales to 1080x1920
FPS = 30
DURATION = 39               # get from `ffprobe -i audio.mp3`
TOTAL_FRAMES = int(DURATION * FPS)
OUT_DIR = "/tmp/vox_frames"
AUDIO = "/data/data/com.termux/files/home/voiceover.mp3"
OUTPUT = "/data/data/com.termux/files/home/video-output.mp4"
BG_DIR = "/data/data/com.termux/files/home/vox_bg"
FONT = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
ACCENT = (255, 160, 50)    # orange/gold accent
WHITE  = (255, 255, 255)
GRAY   = (180, 180, 190)
os.makedirs(OUT_DIR, exist_ok=True)

# ===== BACKGROUNDS =====
# Pre-download with Pexels API, then pre-darken once
bg_paths = sorted([os.path.join(BG_DIR, f) for f in os.listdir(BG_DIR) if f.endswith('.jpg')])
bgs = []
for p in bg_paths:
    try:
        img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dark)
        for i in range(H): dd.line([(0,i),(W,i)], fill=(0,0,0,int(50+80*i/H)))
        bgs.append(Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB"))
    except: bgs.append(None)

# ===== SENTENCE TIMING =====
# (start_sec, end_sec, subtitle, scene_title, emoji, bg_idx)
sentences = [
    (0,  4,  "Sentence one.",                   "TITLE",       "🐷", 0),
    (4,  8,  "Sentence two.",                    "TITLE 2",     "🐔", 1),
    (8,  12, "Sentence three with auto-wrap.",   "TITLE 3",     "🦆", 2),
]

# ===== FONTS (load once) =====
try:
    TF = ImageFont.truetype(FONT, 42)   # scene title
    SF = ImageFont.truetype(FONT, 30)   # subtitle
    EF = ImageFont.truetype(FONT, 50)   # emoji
except: TF = SF = EF = ImageFont.load_default()

def ease(t): return 1 - (1-t)**3

# ===== RENDER LOOP =====
for fn in range(TOTAL_FRAMES):
    sec = fn / FPS
    # Find active sentence
    cur = sentences[-1]
    for s in sentences:
        if s[0] <= sec < s[1]: cur = s; break
    ss, se, text, title, emoji, bg_idx = cur
    sp = max(0, min(1, (sec-ss)/(se-ss)))

    # Get background
    img = (bgs[bg_idx] if bg_idx < len(bgs) and bgs[bg_idx]
           else Image.new("RGB", (W,H), (20,20,35))).copy()
    draw = ImageDraw.Draw(img)

    # Particles
    for _ in range(15):
        px = int((math.sin(sec*2+_*2.3)*0.5+0.5)*W)
        py = int((math.cos(sec*1.7+_*1.9)*0.3+0.5)*H+H*0.2)
        draw.ellipse([px,py,px+3,py+3], fill=(*ACCENT,30))

    # Accent bar
    draw.rounded_rectangle([W//2-int(ease(sp)*180),int(H*0.10)-2,W//2+int(ease(sp)*180),int(H*0.10)+3],2,fill=ACCENT)

    # Emoji + title
    draw.text((W//2,int(H*0.15)), emoji, fill=(255,255,255,int(ease(sp)*200+55)), font=EF, anchor="mm")
    draw.text((W//2,int(H*0.22)), title, fill=(*ACCENT,int(ease(sp)*200+55)), font=TF, anchor="mm")

    # Subtitle — auto-wrap at 28 chars, max 3 lines
    fade = min(1, (sec-ss)*3)
    lines = []
    for line in text.split('\n'):
        while len(line) > 28:
            at = line.rfind(' ',0,28); at = at if at>0 else 28
            lines.append(line[:at].strip()); line = line[at:].strip()
        if line: lines.append(line)
    if len(lines) > 3: lines = lines[:3]; lines[-1] = lines[-1][:-3]+'...'

    bh = len(lines)*36+36; by = int(H*0.72)
    draw.rounded_rectangle([15,by,W-15,by+bh],6,fill=(0,0,0,160))
    for li, line in enumerate(lines):
        draw.text((W//2,by+20+li*36), line, fill=(*WHITE,int(fade*230)), font=SF, anchor="mm")

    # Progress bar
    pw = int((W-60)*(fn/TOTAL_FRAMES))
    draw.rounded_rectangle([30,H-30,30+pw,H-24],2,fill=ACCENT)
    img.save(os.path.join(OUT_DIR, f"frame_{fn:05d}.png"))
    if fn % 60 == 0: print(f"  {fn}/{TOTAL_FRAMES} ({int(fn/TOTAL_FRAMES*100)}%)")

# ===== STITCH WITH FFMEPG =====
subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",OUT_DIR+"/frame_%05d.png",
    "-i",AUDIO,"-c:v","libx264","-crf","20","-preset","fast","-vf","scale=1080:1920",
    "-c:a","aac","-shortest","-pix_fmt","yuv420p",OUTPUT], capture_output=True)
import shutil
shutil.rmtree(OUT_DIR)
print(f"✅ {OUTPUT}")
