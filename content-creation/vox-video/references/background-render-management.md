# Background Render Management (Proactive Strategy)

## Problem

Long Cairo renders (600-12,000+ frames) on budget VPS (2GB RAM, 1 core) take 2-60 minutes. The sshpass SSH session terminates after the foreground timeout (`timeout=N`) or Hermes tool timeout, killing the render process mid-way with partial frames on disk. The user sees a truncated video.

Unlike the crash-recovery approach in `render-restart.md`, this strategy **proactively manages** the render lifecycle so you never lose progress.

## Patterns

### Pattern A: Background + Wait (Simple)

Best for renders <5 minutes where the 60s wait clamp isn't fatal.

```bash
# Start in background
terminal(background=true, notify_on_complete=true, timeout=600)
# Command: ssh VPS "cd /project && source venv && python3 render.py"

# Poll by checking frame count
terminal(command="sleep 30 && ssh VPS 'ls frames/ | wc -l'")

# When frames == TOTAL_FRAMES, stitch
terminal(command="ssh VPS 'ffmpeg -y -framerate 30 -i frames/frame_%05d.png ...'")
```

**Limitation:** `process(action='wait')` is clamped to 60s max. If the render exceeds 60s, you get a timeout notification but the process KEEPS RUNNING. Poll frame count instead.

### Pattern B: Background + Periodic Poll + Frame-Count Gate

Best for renders 5-60 minutes (e.g. 7min song = 12,000 frames at 30fps).

```
1. terminal(background=true, notify_on_complete=true, timeout=600)
   → Runs render.py on VPS (silent exit notification when done)

2. While frames < TOTAL_FRAMES:
     terminal(command="sleep 120 && ssh VPS 'ls frames/ | wc -l && ps aux | grep python3 | grep -v grep | head -2'")
     → Shows: frame count + whether python3 is still running
     → If python3 exited but frames < TOTAL: crashed → run continuation script

3. When frames == TOTAL_FRAMES:
     terminal(command="ssh VPS 'ffmpeg -y -framerate 30 ...'")
     → Stitch
```

**Polling intervals by video length:**

| Duration | Frames @30fps | Poll every |
|----------|--------------|------------|
| 20s      | 600          | 30s        |
| 30s      | 900          | 60s        |
| 60s      | 1,800        | 120s       |
| 3min     | 5,400        | 300s       |
| 7min     | 12,600       | 300s       |

### Pattern C: Split into Batches + Stitch

For extremely long renders (>10 min), split the frame range and run multiple background renderers:

```python
# Script accepts START and END frame args
import sys
start = int(sys.argv[1])
end = int(sys.argv[2])
for fn in range(start, end):
    # ... render frame ...
```

Run in parallel:
```bash
terminal(bg, timeout=600, cmd="python3 render.py 0 3000")
terminal(bg, timeout=600, cmd="python3 render.py 3000 6000")
terminal(bg, timeout=600, cmd="python3 render.py 6000 9000")
terminal(bg, timeout=600, cmd="python3 render.py 9000 12000")
```

**Concatenate:** After all 4 complete, use ffmpeg concat.

## VPS Process Lifecycle Debugging

When a render seems stuck or killed, diagnose with:

```bash
# Is python3 still running?
ps aux | grep python3 | grep -v grep

# How many frames exist?
ls frames/ | wc -l

# What was the last log line? (if output was captured)
# Check the background process output via process(action='log')

# Is disk full?
df -h /
```

## Performance Reference (LowendViet VPS, 540x960 Cairo, 1-core/2GB)

- **Cairo render:** ~3 frames/sec → 20s video (600 frames) ≈ 3.5 min
- **Cairo render, complex frames (karaoke + bg video):** ~2 frames/sec → 20s ≈ 5 min
- **FFmpeg stitch (600 frames → mp4):** ~15-20s
- **FFmpeg re-encode (compression):** ~10-15s
- **Memory:** Python + Cairo ≈ 25-50MB peak

## Key Lessons from Production (July 2026)

1. **`process(action='wait')` is clamped to 60s**, not the requested timeout. Always poll frame count instead of relying on wait.
2. **Background+notify keeps the process alive** even after the SSH session would have timed out. The notification tells you when it exits, but if the exit was a crash (not completion), you need the frame-count gate to detect it.
3. **SSH connection reset (Broken pipe / Connection reset by peer)** usually means the VPS ran out of memory (OOM killer). Check `dmesg | tail -20` or `free -h` on the VPS. For 512MB instances, split renders into smaller batches.
4. **The render completes on VPS even after your local sshpass times out.** The Python process keeps running because nohup/SIGHUP handling in bash scripts keeps background processes alive. Don't assume a timeout = render failure — always check frame count.
