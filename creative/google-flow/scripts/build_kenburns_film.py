#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dựng phim từ ảnh AI + lời thoại edge-tts: Ken Burns (zoompan) -> concat -> adelay/amix -> MP4.

Cách dùng:
  1. Đặt ảnh trong thư mục scenes/, tên scene1a.jpeg... (mỗi cảnh 2 biến thể a/b)
  2. Sửa NARRATION (4 cảnh, lời thoại tiếng Việt có dấu — user yêu cầu full diacritics)
  3. python build_kenburns_film.py

Yêu cầu: ffmpeg trong PATH, python + edge-tts (`pip install edge-tts`).
Đã chạy thành công: 8 ảnh 2752x1536 -> phim 1920x1080 47.9s.
"""
import asyncio, json, os, subprocess, sys

BASE = r"C:\Users\BAO\miko-dragon-film"   # đổi theo project
SCENES = os.path.join(BASE, "scenes")
OUT = os.path.join(BASE, "film.mp4")
TMP = os.path.join(BASE, "tmp")
os.makedirs(TMP, exist_ok=True)

IMAGES = ["scene1a","scene1b","scene2a","scene2b","scene3a","scene3b","scene4a","scene4b"]
NARRATION = [
    ("scene1", "Giữa khu rừng nấm phát sáng huyền ảo, cô bé Miko phát hiện một chú rồng con đang say giấc. Trái tim em rộn ràng, từ nay em không còn cô đơn nữa."),
    ("scene2", "Miko và rồng con cùng nhau bay lượn trên thung lũng xanh ngát. Gió thổi tung mái tóc, tiếng cười vang khắp bầu trời. Tình bạn tuyệt vời nhất là được cùng nhau tự do."),
    ("scene3", "Bỗng mây đen kéo đến, cơn bão khổng lồ đe dọa cả khu rừng. Không hề nao núng, Miko và rồng con dũng cảm đứng lên. Một ngọn lửa vàng rực rỡ bùng lên xua tan bóng tối."),
    ("scene4", "Cơn bão tan, cầu vồng bảy sắc hiện lên. Miko ôm chặt rồng con trong ánh hoàng hôn ấm áp. Tình bạn chân thành có thể chiến thắng mọi thử thách."),
]
VOICE = "vi-VN-HoaiMyNeural"   # đổi giọng nếu cần (vi-VN-NamMinhNeural...)
RATE = "+8%"

def run(cmd):
    print(">>", " ".join(cmd)[:200])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit(1)
    return r

def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    return float(json.loads(r.stdout)["format"]["duration"])

async def gen_tts(text, path):
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)

# 1) Lời thoại: 1 file/cảnh, đo duration
print("=== 1. Lời thoại ===")
durs = []
for name, text in NARRATION:
    p = os.path.join(TMP, f"voice_{name}.mp3")
    asyncio.run(gen_tts(text, p))
    durs.append(probe_duration(p))
    print(f"  {name}: {durs[-1]:.2f}s")

# 2) Mỗi cảnh 2 ảnh; mỗi clip = (thoại_cảnh + 1.0)/2 + 0.4s
clip_dur = []
for d in durs:
    per = (d + 1.0) / 2 + 0.4
    clip_dur.extend([per, per])

print("=== 2. Render clip Ken Burns ===")
clips = []
for i, (name, per) in enumerate(zip(IMAGES, clip_dur)):
    img = os.path.join(SCENES, name + ".jpeg")
    out = os.path.join(TMP, f"clip{i}.mp4")
    frames = int(per * 30)
    if i % 2 == 0:  # zoom-in giữa khung
        vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
              f"zoompan=z='min(zoom+0.0007,1.14)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30")
    else:           # zoom-in + pan trái->phải
        vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
              f"zoompan=z='min(zoom+0.0009,1.18)':d={frames}:x='(iw-iw/zoom)*(on/{frames})':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30")
    run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-vf", vf,
         "-t", f"{per:.3f}", "-r", "30",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out])
    clips.append(out)

# 3) Concat
print("=== 3. Ghép clip ===")
listf = os.path.join(TMP, "list.txt")
with open(listf, "w") as f:
    for c in clips:
        f.write(f"file '{c}'\n")
video = os.path.join(TMP, "video_silent.mp4")
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listf,
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", video])
vdur = probe_duration(video)
print(f"  video {vdur:.2f}s")

# 4) Mux lời thoại đúng cảnh: offset cộng dồn, adelay + amix (lưu ý: voice là input 1..N)
print("=== 4. Mux âm thanh ===")
offsets = [0.0]
for k in range(3):
    offsets.append(offsets[-1] + durs[k] + 1.0)
inputs, filters = [], []
for k in range(4):
    p = os.path.join(TMP, f"voice_scene{k+1}.mp3")
    inputs += ["-i", p]
    start = offsets[k]
    filters.append(f"[{k+1}:a]adelay={int(start*1000)}|{int(start*1000)},apad[a{k}]")
mix = "".join(f"[a{k}]" for k in range(4)) + f"amix=inputs=4:normalize=0,atrim=0:{vdur:.2f},afade=t=out:st={vdur-1.5:.2f}:d=1.5[aout]"
run(["ffmpeg", "-y", "-i", video, *inputs,
     "-filter_complex", ";".join(filters + [mix]),
     "-map", "0:v", "-map", "[aout]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT])
print(f"\n✅ {OUT} — {probe_duration(OUT):.2f}s")
