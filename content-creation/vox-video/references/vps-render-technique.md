# Budget VPS Render Technique (LowendViet / 2GB RAM, 1-core)

When running Cairo renders on a budget VPS via SSH, default command timeouts (120-180s) kill long renders mid-way. This document covers reliable execution patterns.

## 🚨 CRITICAL: Multiple ffmpeg processes = DEADLOCK

**On a 1-core VPS, each additional ffmpeg process cuts encoding speed proportionally.** If you start multiple encodes (from aborted runs, overlapping background tasks), they compete for the single CPU:

```
1 process: ~16fps encode → 5800 frames in ~6 min
3 processes: ~5fps each → 5800 frames in ~20 min
```

**Symptom:** ffmpeg runs for 5+ minutes, output grows slowly, then process gets killed with partial output.

**Fix:** Always kill ALL ffmpeg processes before starting a new encode:

```bash
sshpass -p 'PASS' ssh -p PORT root@IP "pkill -9 ffmpeg; sleep 1"
```

## Reliable ffmpeg: setsid + log file

The **most reliable** way to run ffmpeg on a 1-core VPS (survives SSH disconnects):

```bash
sshpass -p 'PASS' ssh -p PORT root@IP '
  source /root/voxenv/bin/activate
  setsid ffmpeg -y -framerate 30 -i /root/frames/frame_%05d.png \
    -i /root/audio.mp3 \
    -c:v libx264 -crf 28 -preset ultrafast \
    -c:a aac -shortest -pix_fmt yuv420p \
    /root/output.mp4 \
    < /dev/null > /root/ffmpeg_log.txt 2>&1 &
  echo "PID=$!"
'
```

Then check completion:
```bash
# Check if still running:
sshpass ... "ps aux | grep ffmpeg | grep -v grep | wc -l"
# Should be "0" when done

# Verify output:
sshpass ... "ls -lh /root/output.mp4"
sshpass ... "ffprobe -v error -show_entries format=duration -of csv=p=0 /root/output.mp4"
# Should return the actual duration, not empty
```

## ⚠️ DON'T upscale 1080p on 1-core VPS

**On a 1-core VPS, encoding 5800+ frames at 1080p takes 8-15 minutes.** The SSH session or terminal timeout may kill it before completion.

**Solution:** Keep native 720p (1280×720):

```bash
# ✅ FAST (1-core VPS):
ffmpeg -y -framerate 30 -i frames/%05d.png ... -pix_fmt yuv420p /root/output.mp4

# ❌ SLOW (avoids this):
... -vf scale=1920:1080 ...
```

Render at 1280×720 natively in Cairo (W=1280, H=720). The image quality difference is minimal for text-heavy finance/facts content.

## Corrupted MP4: "moov atom not found"

If ffprobe returns "moov atom not found" or empty output, the MP4 was truncated mid-encode. **Do not deliver.** Re-run ffmpeg.

**Common causes:**
1. ffmpeg killed by timeout (SSH disconnection or Hermes terminal timeout)
2. Multiple ffmpeg processes writing to the same output file
3. Disk space exhaustion

## Background Render + Poll Pattern

For long renders (>3000 frames), use Hermes `terminal(background=true, notify_on_complete=true)` but note that the notification fires when the SSH command completes, which may be only the render script (not ffmpeg):

```python
# In render script, run ffmpeg as a subprocess:
subprocess.run(["ffmpeg", "-y", ...], check=True)
```

The script's `subprocess.run()` blocks until ffmpeg finishes, so the background notification fires after everything is done.

## VPS Render Time (measured, LowendViet 2GB/1-core x86_64)

| Duration | Frames | Cairo render | ffmpeg 720p | Total |
|----------|-------|-------------|-------------|-------|
| 20s      | 600   | ~8-12s      | ~3s         | ~15s  |
| 54s      | 1624  | ~2 min      | ~15s        | ~2.5 min |
| 91s      | 2730  | ~4 min      | ~30s        | ~4.5 min |
| 160s     | 4800  | ~6 min      | ~3-4 min    | ~10 min |
| 194s     | 5817  | ~7 min      | ~4-5 min    | ~12 min |

**VPS vs Phone:** ~2× faster than Termux ARM64 for Cairo rendering, but ffmpeg is slower on 1-core (phone has 8 cores for encoding).

## Pre-FFmpeg Verification

Before running ffmpeg, verify ALL frames exist:

```bash
total=5817
count=$(sshpass ... "ls frames/ | wc -l")
if [ "$count" -eq "$total" ]; then
    echo "All $total frames ready"
else
    echo "MISSING: $count/$total — DON'T RUN FFMPEG"
fi
```

## Render time budget (real data from July 2026 session)

- 5846 frames (194s @ 30fps): Cairo render ~7 min, ffmpeg ~5 min → **total ~12 min**
- Use `sed -i 's/shutil.rmtree/## shutil.rmtree/' render_script.py` to KEEP frames after ffmpeg fails
- If frames are deleted, you must re-render (~7 min wasted)
