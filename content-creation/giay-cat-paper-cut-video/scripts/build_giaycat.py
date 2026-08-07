# -*- coding: utf-8 -*-
"""Render video giay cat 3 lop parallax: nen (zoom cham) + NV (tron phai) + tien canh (tron trai).
Dung: python build_giaycat.py  (can: img/01-15, voice/c1-5.mp3, epic_music.m4a)
"""
import subprocess, os, sys

BASE = r"C:\Users\BAO\giay-cat"
OUT = os.path.join(BASE, "render")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1280, 720, 30
PAD = 2.5

NEN = [1, 4, 7, 10, 13]   # background jfif
NV = [2, 5, 8, 11, 14]    # character png (alpha, cut_boundary)
TIEN = [3, 6, 9, 12, 15]  # foreground png (alpha)

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("ERR:", r.stderr[-1200:])
        sys.exit(1)

def dur_ms(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(out.stdout.strip()) * 1000

durs = [dur_ms(os.path.join(BASE, "voice", f"c{i}.mp3")) / 1000.0 + PAD for i in range(1, 6)]
total = sum(durs)
print(f"Tong: {total:.1f}s | Canh: {[f'{d:.1f}' for d in durs]}")

for i in range(5):
    clip = os.path.join(OUT, f"clip{i+1}.mp4")
    if os.path.exists(clip):
        continue
    frames = int(durs[i] * FPS)
    vf = (
        f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"zoompan=z='min(zoom+0.0011,1.07)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}[bg];"
        f"[1:v]format=rgba,scale=540:-1[nv0];"
        f"[2:v]format=rgba,scale=820:-1[fg0];"
        f"[bg][nv0]overlay=x='80+{int(frames*0.35)}*t/{frames}':y='H-430'[bg2];"
        f"[bg2][fg0]overlay=x='W-760-{int(frames*0.5)}*t/{frames}':y='H-620'[out]"
    )
    print(f"  canh {i+1}: {durs[i]:.1f}s ({frames}f)")
    sh(["ffmpeg", "-y", "-loop", "1", "-i", os.path.join(BASE, "img", f"{NEN[i]:02d}.jfif"),
        "-loop", "1", "-i", os.path.join(BASE, "img", f"{NV[i]:02d}.png"),
        "-loop", "1", "-i", os.path.join(BASE, "img", f"{TIEN[i]:02d}.png"),
        "-filter_complex", vf, "-map", "[out]", "-t", f"{durs[i]:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", clip])

listf = os.path.join(OUT, "list.txt")
with open(listf, "w") as f:
    for i in range(5):
        f.write(f"file '{os.path.join(OUT, f'clip{i+1}.mp4')}'\n")
print("Concat...")
sh(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listf, "-c", "copy",
    os.path.join(OUT, "video_silent.mp4")])

print("Mix audio...")
start = 0.0
filters, inputs = [], ["-i", os.path.join(OUT, "video_silent.mp4")]
for i in range(5):
    inputs += ["-i", os.path.join(BASE, "voice", f"c{i+1}.mp3")]
    ms = int(start * 1000)
    filters.append(f"[{i+1}:a]adelay={ms}|{ms}[v{i+1}]")
    start += durs[i]
filters.append("[v1][v2][v3][v4][v5]amix=inputs=5:duration=longest:normalize=0,"
               f"afade=t=out:st={max(0,total-3)}:d=3,volume=1.7[va]")
filters.append(f"[6:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume=0.05,"
               f"afade=t=in:st=0:d=2,afade=t=out:st={total-3:.2f}:d=3[bg]")
filters.append("[va][bg]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[a]")
inputs += ["-i", os.path.join(BASE, "epic_music.m4a")]
sh(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
    "-map", "0:v", "-map", "[a]", "-shortest",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    os.path.join(BASE, "giay_cat_2phut.mp4")])
print("DONE: giay_cat_2phut.mp4")
