#!/usr/bin/env python3
"""Template: VOX video with kinetic typography, MC host, 16:9 landscape (US market)"""
import cairocffi as cairo
import math, os, subprocess, random
from PIL import Image, ImageDraw

AUDIO = "/path/to/audio.mp3"
OUT_DIR = "/tmp/frames"
OUTPUT = "/tmp/output.mp4"
FPS = 30
W, H = 1280, 720  # 16:9 landscape
GOLD = (0.88, 0.55, 0.10)
GREEN = (0.20, 0.78, 0.40)
RED = (0.90, 0.25, 0.20)
GRAY = (0.40, 0.42, 0.48)

r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO], capture_output=True, text=True)
DURATION = float(r.stdout.strip()) + 1.5
TOTAL = int(DURATION * FPS)
print(f"{DURATION:.1f}s, {TOTAL} frames")

# --- MC Host (oval cutout) ---
mc_pil = Image.open("/path/to/mc_image.png").convert("RGBA").resize((160, 200), Image.LANCZOS)
mask = Image.new("L", (160, 200), 0)
ImageDraw.Draw(mask).ellipse([5, 5, 155, 195], fill=255)
mc_pil.putalpha(mask)
mc_surf = cairo.ImageSurface.create_for_data(bytearray(mc_pil.tobytes()), cairo.FORMAT_ARGB32, 160, 200)

# MC positions per scene (change for variety)
mc_positions = [
    (W - 180, H - 230),  # Scene 1: bottom-right
    (20, H - 230),       # Scene 2: bottom-left
    (W - 180, 50),       # Scene 3: top-right
    (20, 50),            # Scene 4: top-left
    (W//2 - 80, H-230),  # Scene 5: bottom-center
    (W - 180, H - 200),  # Scene 6: bottom-right
]

os.makedirs(OUT_DIR, exist_ok=True)

# Particles
particles = [{'x':random.uniform(0,W),'y':random.uniform(0,H),'vx':random.uniform(-0.3,0.3),'vy':random.uniform(-0.3,0.3),'sz':random.uniform(1.5,4),'ph':random.uniform(0,2*math.pi)} for _ in range(40)]

# SCENES: (start_sec, end_sec, [line1, line2, ...], icon_emoji, short_title)
scenes = [
    (0, 8, ["Hook line 1", "Hook line 2", "Hook line 3"], "🎯", "TITLE"),
    (8, 18, ["Point 1: concept", "explanation detail"], "📌", "POINT ONE"),
    # ... add more scenes
]

for fn in range(TOTAL):
    sec = fn / FPS
    ss, se = scenes[-1][0], scenes[-1][1]
    words = scenes[-1][2]
    for s in scenes:
        if s[0] <= sec < s[1]:
            ss, se, words = s
            break
    sp = (sec - ss) / max(se - ss, 0.01)
    si = [i for i, s in enumerate(scenes) if s[0] == ss][0]
    
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surface)
    ctx.set_source_rgb(0.06, 0.10, 0.20)  # Navy dark
    ctx.paint()
    
    # Glow
    gx = W/2 + math.sin(sec*0.15)*100
    gy = H/2 + math.cos(sec*0.12)*80
    rg = cairo.RadialGradient(gx, gy, 0, gx, gy, 500)
    rg.add_color_stop_rgba(0, *GOLD, 0.04)
    rg.add_color_stop_rgba(0.5, *GOLD, 0.01)
    rg.add_color_stop_rgba(1, 0.06, 0.10, 0.20, 0)
    ctx.set_source(rg); ctx.paint()
    
    # Particles
    for p in particles:
        p['x'] += p['vx']+math.sin(sec*0.5+p['ph'])*0.3
        p['y'] += p['vy']+math.cos(sec*0.4+p['ph'])*0.3
        p['x'] %= W; p['y'] %= H
        ctx.set_source_rgba(*GOLD, (0.15+0.1*math.sin(sec*0.5+p['ph']))*(p['sz']/4))
        ctx.arc(p['x'], p['y'], p['sz']*(0.8+0.2*math.sin(sec+p['ph'])), 0, 2*math.pi)
        ctx.fill()
    
    # --- KINETIC TYPOGRAPHY (NOT slideshow!) ---
    wa = min(1, sp/0.2) if sp < 0.2 else (1 if sp < 0.85 else max(0, (1-sp)/0.15))
    if wa > 0.01:
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(30)
        text_x = 80
        total_h = len(words)*48
        for wi, wl in enumerate(words):
            lp = max(0, min(1, (sp-wi*0.1)/0.2))  # staggered per line
            if lp < 0.01: continue
            cy = H//2 - total_h//2 - 40 + wi*48 - (1-lp)*25  # slide-up
            ctx.set_source_rgba(1, 1, 1, lp*0.95)
            ctx.move_to(text_x, cy)
            ctx.show_text(wl)
    
    # --- MC HOST ---
    mcx, mcy = mc_positions[si % len(mc_positions)]
    bob = math.sin(sec * 1.5) * 5  # floating animation
    ctx.set_source_rgba(*GOLD, 0.08+0.04*math.sin(sec))
    ctx.arc(mcx+80, mcy+100+bob, 90, 0, 2*math.pi)
    ctx.fill()
    ctx.save()
    ctx.translate(mcx, mcy+bob)
    ctx.set_source_surface(mc_surf, 0, 0)
    ctx.paint_with_alpha(0.85)
    ctx.restore()
    ctx.set_font_size(11)
    ctx.set_source_rgba(*GOLD, 0.5)
    ctx.move_to(mcx+40, mcy+218+bob)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.show_text("YOUR HOST")
    
    # Progress & disclaimer
    pct = sec/DURATION
    ctx.set_source_rgba(*GOLD, 0.5)
    ctx.rectangle(0, H-6, W*pct, 6); ctx.fill()
    ctx.set_source_rgba(*GRAY, 0.15)
    ctx.rectangle(W*pct, H-6, W*(1-pct), 6); ctx.fill()
    if sec >= scenes[-1][0]:
        da = min(1, (sec-scenes[-1][0])/2)
        ctx.set_font_size(12)
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_source_rgba(*GRAY, da*0.6)
        ctx.move_to(20, H-30)
        ctx.show_text("Educational purposes only. Not financial advice.")
    
    surface.write_to_png(f"{OUT_DIR}/frame_{fn:05d}.png")
    surface.finish()
    if fn%500==0: print(f"  {fn}/{TOTAL}")

print("Stitching...")
subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{OUT_DIR}/frame_%05d.png","-i",AUDIO,"-c:v","libx264","-crf","18","-preset","fast","-c:a","aac","-shortest","-pix_fmt","yuv420p","-vf","scale=1920:1080:flags=lanczos",OUTPUT],check=True)
import shutil; shutil.rmtree(OUT_DIR)
print("Done!")
