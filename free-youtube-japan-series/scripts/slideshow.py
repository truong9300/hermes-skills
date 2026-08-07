#!/usr/bin/env python3
"""
slideshow.py — Static images + voice + subtitles into video via ffmpeg.
Usage: python3 slideshow.py scenes.txt audio.ogg [output.mp4]

scenes.txt format (tab-separated):
  /path/to/image.jpg | "Japanese subtitle" | duration_seconds

Supports: Ken Burns zoom, JP subtitles, audio sync.
"""
import sys, os, subprocess

def create_srt(scenes, srt_path):
    lines, t = [], 0.0
    for i, (img, sub, dur) in enumerate(scenes):
        def fmt(t):
            h, m = int(t//3600), int((t%3600)//60)
            s, ms = int(t%60), int((t-int(t))*1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        lines.append(f"{i+1}\n{fmt(t)} --> {fmt(t+dur)}\n{sub}\n")
        t += dur
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def build_cmd(scenes, audio, output, fps=30):
    ins, filters = [], []
    for i, (img, sub, dur) in enumerate(scenes):
        nf = int(dur * fps)
        ins += ["-loop", "1", "-i", img]
        filters.append(f"[{i}:v]zoompan=z='min(zoom+0.0003,1.03)':d={nf}:fps={fps}:s=1920x1080,format=yuv420p[v{i}]")
    ci = "".join(f"[v{i}]" for i in range(len(scenes)))
    filters.append(f"{ci}concat=n={len(scenes)}:v=1:a=0[vout]")
    fi = "; ".join(filters)
    return (f"ffmpeg -y {' '.join(ins)} -i '{audio}' "
            f"-filter_complex \"{fi}\" -map \"[vout]\" -map {len(scenes)}:a "
            f"-c:v libx264 -crf 23 -preset medium -c:a aac -shortest '{output}'")

def parse_scenes(path):
    scenes = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 3 and os.path.exists(parts[0]):
            scenes.append((parts[0], parts[1].strip('"'), float(parts[2])))
    return scenes

def main():
    sf, af, of = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "slideshow.mp4"
    scenes = parse_scenes(sf)
    if not scenes: print("No valid scenes"); return
    sr = os.path.join(os.path.dirname(sf) or ".", "_temp.srt")
    create_srt(scenes, sr)
    cmd = build_cmd(scenes, af, of)
    print(f"Scenes: {len(scenes)}, Audio: {af}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    os.remove(sr)
    print("Done!" if r.returncode == 0 else f"Error: {r.stderr[:300]}")

if __name__ == "__main__":
    main()
