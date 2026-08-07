#!/usr/bin/env python3
"""
DCA Explainer Template — Cairo render 16:9 landscape
Features: kinetic typography, particles, animated charts, MC host overlay
Copy this and modify: scenes[], AUDIO path, OUTPUT path, MC image path, voice
"""
import cairocffi as cairo
import math, os, subprocess, random
from PIL import Image, ImageDraw

# === CONFIG — sửa các đường dẫn này ===
AUDIO = "/root/tts.mp3"               # Đường dẫn audio TTS
OUT_DIR = "/root/render_frames"         # Thư mục frame tạm
OUTPUT = "/root/output.mp4"             # File output
MC_IMAGE = "/root/mc.png"               # Ảnh MC host (ovál cutout tự động)

FPS = 30
W, H = 1280, 720                       # 16:9 landscape
GOLD = (0.88, 0.55, 0.10)
GREEN = (0.20, 0.78, 0.40)
RED = (0.90, 0.25, 0.20)
GRAY = (0.40, 0.42, 0.48)

r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
    "-of","csv=p=0",AUDIO],capture_output=True,text=True)
DURATION = float(r.stdout.strip()) + 0.5
TOTAL = int(DURATION * FPS)

# === MC Host (ovál cutout) ===
if os.path.exists(MC_IMAGE):
    mc_pil = Image.open(MC_IMAGE).convert("RGBA").resize((160,200),Image.LANCZOS)
    mask = Image.new("L",(160,200),0)
    ImageDraw.Draw(mask).ellipse([5,5,155,195],fill=255)
    mc_pil.putalpha(mask)
    mc_arr = bytearray(mc_pil.tobytes())
    mc_surf = cairo.ImageSurface.create_for_data(mc_arr,cairo.FORMAT_ARGB32,160,200)
else:
    mc_surf = None

# MC positions per scene
MC_POS = [(W-180,H-230),(20,H-230),(W-180,30),(20,30),(W//2-80,H-230),(W-180,H-200)]

# === SCENES — sửa nội dung ở đây ===
scenes = [
    (0, 6.5, ["Imagine buying the same stock", "every month...", "sometimes when it's cheap,", "sometimes when it's expensive"]),
    (6.5, 14, ["Most investors try to", "time the market.", "Buy low, sell high.", "Sounds simple, right?"]),
    (14, 27, ["Dollar Cost Averaging", "solves this.", "Invest a fixed amount", "at regular intervals."]),
    (27, 40, ["Jan: $100 = 1 share", "Feb: $50 = 2 shares", "Mar: $80 = 1.25 sh.", "Buy MORE when cheap!"]),
    (40, 50, ["4.25 shares total", "Avg cost: $70.59", "Avg market: $76.67", "You beat the market!"]),
    (50, 54.1, ["Educational purposes only.", "Not financial advice."]),
]
icons = ["🎯","⚠️","💡","📊","✅","⚖️"]
titles = ["TITLE 1","TITLE 2","TITLE 3","TITLE 4","TITLE 5","DISCLAIMER"]

# Particles
parts = [{'x':random.uniform(0,W),'y':random.uniform(0,H),
    'vx':random.uniform(-0.3,0.3),'vy':random.uniform(-0.3,0.3),
    'sz':random.uniform(1.5,4.0),'ph':random.uniform(0,2*math.pi)} for _ in range(40)]

os.makedirs(OUT_DIR,exist_ok=True)
print(f"Render: {DURATION:.1f}s, {TOTAL} frames")

for fn in range(TOTAL):
    sec = fn/FPS
    ss,se = scenes[-1][0],scenes[-1][1]
    words = scenes[-1][2]
    for s in scenes:
        if s[0]<=sec<s[1]: ss,se,words=s; break
    sp = (sec-ss)/max(se-ss,0.01)
    si = [i for i,s in enumerate(scenes) if s[0]==ss][0]
    
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H)
    ctx = cairo.Context(surface)
    
    # Background
    ctx.set_source_rgb(0.06,0.10,0.20)
    ctx.paint()
    
    # Glow
    rg = cairo.RadialGradient(W/2+math.sin(sec*0.15)*100,H/2+math.cos(sec*0.12)*80,0,
        W/2+math.sin(sec*0.15)*100,H/2+math.cos(sec*0.12)*80,500)
    rg.add_color_stop_rgba(0,*GOLD,0.04)
    rg.add_color_stop_rgba(0.5,*GOLD,0.01)
    rg.add_color_stop_rgba(1,0.06,0.10,0.20,0)
    ctx.set_source(rg); ctx.paint()
    
    # Particles
    for p in parts:
        p['x'] += p['vx']+math.sin(sec*0.5+p['ph'])*0.3
        p['y'] += p['vy']+math.cos(sec*0.4+p['ph'])*0.3
        p['x'] %= W; p['y'] %= H
        a = 0.15+0.1*math.sin(sec*0.5+p['ph'])
        ctx.set_source_rgba(*GOLD,a*(p['sz']/4))
        ctx.arc(p['x'],p['y'],p['sz']*(0.8+0.2*math.sin(sec+p['ph'])),0,2*math.pi)
        ctx.fill()
    
    # Icon + title
    mx,my = MC_POS[si]; ix = 100 if my<100 else 25
    ia = min(1,sp/0.15)
    if ia>0.01:
        ctx.set_source_rgba(*GOLD,ia); ctx.set_font_size(36); ctx.move_to(ix,42); ctx.show_text(icons[si])
        ctx.set_font_size(18)
        ctx.select_font_face("DejaVu Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        ctx.move_to(ix+43,35); ctx.show_text(titles[si])
    
    ctx.set_source_rgba(*GRAY,0.25); ctx.set_font_size(13); ctx.move_to(W-70,28)
    ctx.show_text(f"{si+1}/{len(scenes)}")
    
    # Text (kinetic)
    wa = min(1,sp/0.2) if sp<0.2 else (1 if sp<0.85 else max(0,(1-sp)/0.15))
    if wa>0.01:
        ctx.select_font_face("DejaVu Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(30)
        tx = 80 if si in(0,2,5) else 250
        th = len(words)*48
        for wi,wl in enumerate(words):
            lp = max(0,min(1,(sp-wi*0.1)/0.2))
            if lp<0.01: continue
            cy = H//2-th//2-30+wi*48-(1-lp)*25
            ctx.set_source_rgba(1,1,1,lp*0.95)
            ctx.move_to(tx,cy); ctx.show_text(wl)
    
    # Visuals (per scene — customize)
    va = min(1,max(0,(sp-0.1)/0.15))
    if va>0.01 and si==1:  # Zigzag
        ctx.set_line_width(3)
        for i in range(1,5):
            if i>=4: break
            ctx.set_source_rgba(*GREEN if i%2 else RED,0.4)
            ctx.move_to(550+i*150,450-i%2*120)
            ctx.line_to(550+(i+1)*150,450-(i+1)%2*120); ctx.stroke()
    elif va>0.01 and si==4:  # Result
        for vi,(val,label) in enumerate([("4.25","SHARES"),("$70.59","AVG COST"),("$76.67","AVG PRICE")]):
            ra = max(0,min(1,(va-vi*0.1)/0.15)); yb=260+vi*70
            if ra>0.01:
                ctx.set_font_size(16); ctx.set_source_rgba(*GRAY,ra*0.6)
                ctx.move_to(120,yb); ctx.show_text(label)
                ctx.set_font_size(42)
                ctx.set_source_rgba(*GREEN if vi==2 else(1,1,1),ra*0.9)
                ctx.move_to(380,yb); ctx.show_text(val)
    
    # MC Host
    if mc_surf:
        bob = math.sin(sec*1.5)*5
        ctx.set_source_rgba(*GOLD,0.08+0.04*math.sin(sec))
        ctx.arc(mx+80,my+100+bob,90,0,2*math.pi); ctx.fill()
        ctx.save(); ctx.translate(mx,my+bob)
        ctx.set_source_surface(mc_surf,0,0); ctx.paint_with_alpha(0.85); ctx.restore()
        ctx.set_font_size(11)
        ctx.select_font_face("DejaVu Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        ctx.set_source_rgba(*GOLD,0.5); ctx.move_to(mx+40,my+218+bob); ctx.show_text("YOUR HOST")
    
    # Progress
    pct = sec/DURATION
    ctx.set_source_rgba(*GOLD,0.5); ctx.rectangle(0,H-6,W*pct,6); ctx.fill()
    ctx.set_source_rgba(*GRAY,0.15); ctx.rectangle(W*pct,H-6,W*(1-pct),6); ctx.fill()
    
    surface.write_to_png(f"{OUT_DIR}/frame_{fn:05d}.png")
    surface.finish()
    if fn%500==0: print(f"  {fn}/{TOTAL}")

print("Stitching...")
subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{OUT_DIR}/frame_%05d.png",
    "-i",AUDIO,"-c:v","libx264","-crf","18","-preset","fast",
    "-c:a","aac","-shortest","-pix_fmt","yuv420p",
    "-vf","scale=1920:1080:flags=lanczos",OUTPUT],check=True)
print(f"Output: {OUTPUT}")
import shutil; shutil.rmtree(OUT_DIR)
print("Done!")
