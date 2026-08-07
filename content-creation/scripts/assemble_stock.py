#!/usr/bin/env python3
# assemble_stock.py — Assemble Pexels stock clips + edge-TTS into a documentary video
# Run: python3 assemble_stock.py <2|3|4>
# Needs: ffprobe/ffmpeg installed, TTS .ogg already generated in ../audio/
import os, subprocess, sys

JAPAN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(JAPAN, "audio")
STOCK = os.path.dirname(os.path.abspath(__file__))

CONFIG = {
    "2": {"name": "v2_aokigahara", "audio": "tts-video-02-jp.ogg", "out": "video-02-aokigahara.mp4"},
    "3": {"name": "v3_food",       "audio": "tts-video-03-jp.ogg", "out": "video-03-food.mp4"},
    "4": {"name": "v4_zen",        "audio": "tts-video-04-jp.ogg", "out": "video-04-zen.mp4"},
}

def get_clips(folder):
    clips = []
    for f in sorted(os.listdir(folder)):
        if f.endswith(".mp4"):
            p = os.path.join(folder, f)
            if os.path.getsize(p) > 200 * 1024 * 1024:  # skip >200MB
                print(f"  ! skip {f} (too big)"); continue
            clips.append(p)
    return clips

def analyze(clips):
    durs = []
    for c in clips:
        o = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", c],
                           capture_output=True, text=True)
        try: durs.append(float(o.stdout.strip()))
        except: durs.append(10.0)
    return durs

def timeline(clips, durs, target):
    tl, total, i = [], 0, 0
    while total < target and i <= len(clips) * 3:
        tl.append((clips[i % len(clips)], durs[i % len(durs)]))
        total += durs[i % len(durs)]
        i += 1
    return tl

def make_concat(tl, out):
    lst = os.path.join(STOCK, "concat_list.txt")
    with open(lst, "w") as f:
        for c, _ in tl:
            f.write(f"file '{c}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                   "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
                   "-c:v", "libx264", "-preset", "fast", "-crf", "23", out], check=True)

def slowmo(inp, out, factor=1.5):
    subprocess.run(["ffmpeg", "-y", "-i", inp, "-vf", f"setpts={factor}*PTS", "-an", out], check=True)

def main():
    num = sys.argv[1] if len(sys.argv) > 1 else "2"
    cfg = CONFIG[num]
    audio = os.path.join(AUDIO, cfg["audio"])
    folder = os.path.join(STOCK, cfg["name"])
    out = os.path.join(JAPAN, cfg["out"])

    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1", audio],
                       capture_output=True, text=True)
    target = float(o.stdout.strip())
    print(f"target: {target:.1f}s")

    clips = get_clips(folder)
    durs = analyze(clips)
    tl = timeline(clips, durs, target)
    print(f"timeline: {len(tl)} segments")

    concat = os.path.join(STOCK, f"concat_{num}.mp4")
    make_concat(tl, concat)
    slow = os.path.join(STOCK, f"slow_{num}.mp4")
    slowmo(concat, slow, 1.5)
    # CRITICAL: force -r 30 -vsync cfr on the FINAL encode.
    # Without it, setpts slow-mo output keeps a broken/variable framerate
    # and ffprobe reports 35250s / 0.02 fps (corrupted, unwatchable file).
    subprocess.run(["ffmpeg", "-y", "-i", slow, "-i", audio,
                   "-r", "30", "-vsync", "cfr",
                   "-c:v", "libx264", "-c:a", "aac", "-shortest", out], check=True)
    print(f"DONE: {out}")
    os.remove(concat); os.remove(slow)

if __name__ == "__main__":
    main()
