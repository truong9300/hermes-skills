#!/usr/bin/env python3
"""make_sleep.py — Long-form sleep/study slideshow (30-60 min)."""
import os, subprocess, asyncio, edge_tts
P = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(P, "sleep_script.txt"); TP = os.path.join(P, "sleep_voice.ogg")
BP = os.path.join(P, "bg_30s.mp3"); ID = os.path.join(P, "images")
OP = os.path.join(os.path.dirname(P), "hidden-japan-sleep.mp4")
T = 3600; IV = 450

def g():
    text = open(SP, encoding="utf-8").read()
    async def gen():
        t = edge_tts.Communicate(text, "ja-JP-NanamiNeural", rate="-20%"); await t.save(TP)
    asyncio.run(gen())
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","default=noprint_wrappers=1:nokey=1",TP],capture_output=True,text=True).stdout.strip())
    print(f"  TTS: {d:.0f}s ({d/60:.1f} min)")

def b():
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i","anoisesrc=d=30:c=pink:a=0.3",
        "-f","lavfi","-i","sine=frequency=120:duration=30",
        "-filter_complex","[0:a][1:a]amix=inputs=2:duration=first[out]","-map","[out]",BP],capture_output=True)

def a():
    imgs = sorted([f for f in os.listdir(ID) if f.endswith((".jpg",".png",".jpeg"))])
    lp = os.path.join(P, "slide_list.txt")
    with open(lp,"w") as f:
        for img in imgs: f.write(f"file '{os.path.join(ID,img)}'\nduration {IV}\n")
    lc = int(T/30)+1
    c = ["ffmpeg","-y","-f","concat","-safe","0","-i",lp,"-i",TP,
         "-stream_loop",str(lc),"-i",BP,
         "-filter_complex",
         "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p[v];"
         "[1:a]volume=1.0[voice];[2:a]volume=0.12[bg];[voice][bg]amix=inputs=2:duration=first[a]",
         "-map","[v]","-map","[a]","-t",str(T),"-c:v","libx264","-crf","28","-preset","fast",
         "-c:a","aac","-b:a","128k",OP]
    subprocess.run(c)
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","default=noprint_wrappers=1:nokey=1",OP],capture_output=True,text=True).stdout.strip())
    print(f"✅ {d/60:.1f} min — {OP}")

if __name__ == "__main__":
    if os.path.exists(SP): g()
    b()
    a()
