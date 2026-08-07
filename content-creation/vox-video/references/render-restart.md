# Render Restart Technique (Mid-Frame Recovery)

## Problem

On budget VPS (2GB RAM, 1 core), rendering 900+ frames with Cairo takes 3-4 minutes. The SSH session timeout (default 120s via sshpass) can kill the Python process mid-way, leaving N < TOTAL_FRAMES frames on disk. The user gets a truncated video (e.g. 7s instead of 20s).

## Solution: Resume from Last Frame

Instead of re-rendering from frame 1 (wastes 50-80% time), write a continuation script that skips already-rendered frames:

```python
import os

TOTAL_FRAMES = int(DURATION * FPS)
FRAME_DIR = "frames"
existing = len([f for f in os.listdir(FRAME_DIR) if f.startswith("frame_")])

print(f"Existing: {existing}/{TOTAL_FRAMES} frames")

for fn in range(existing, TOTAL_FRAMES):
    sec = fn / FPS
    
    # ... SAME render code as original render.py ...
    # Draw background, text, karaoke, etc.
    
    surface.write_to_png(os.path.join(FRAME_DIR, f"frame_{fn+1:05d}.png"))
    surface.finish()
    
    if fn % 200 == 0:
        print(f"  {fn+1}/{TOTAL_FRAMES}")

print("CONTINUE DONE")
```

## Workflow

1. **Detect the failure**: Check frame count with `ls frames/ | wc -l`
2. **Write continuation script**: Copy-paste the render loop from the original script, add frame-count check at top
3. **Run continuation**: Same environment, same SSH, outputs missing frames
4. **Stitch with ffmpeg**: Once `existing == TOTAL_FRAMES`, run ffmpeg in a separate call

## Prevention

- Prefer `background=true` + `notify_on_complete=true` over a single long `timeout=N` call
- Set `timeout=600` when possible (the foreground max)
- Periodic polling: `sleep 120 && ls frames/ | wc -l` in a separate terminal call
