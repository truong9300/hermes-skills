# YouTube Frame Extraction for VOX Backgrounds

## Full Workflow (July 2026 — verified production)

This workflow is triggered when Pexels API fails (403, expired key) OR when the user explicitly asks to use original video frames as backgrounds.

```bash
# === 1. Download full video ===
yt-dlp -f "best[height<=480]" -o "original_%(id)s.%(ext)s" "https://youtube.com/watch?v=VIDEO_ID"
# Format 18 (480p) is ~128MB for 32min video. Sufficient for 540x960 backgrounds.

# === 2. Extract 8-10 frames at key timestamps ===
# Space frames evenly throughout the video duration
VIDEO="original_video.mp4"
for ts in 30 120 300 480 720 960 1200 1440 1680 1860; do
    ffmpeg -y -ss $ts -i "$VIDEO" -vframes 1 -q:v 5 "frame_$(printf '%04d' $ts).jpg"
done

# === 3. Resize to 540x960 portrait ===
for f in frame_*.jpg; do
    ffmpeg -y -i "$f" -vf "scale=540:960:force_original_aspect_ratio=increase,crop=540:960" \
        -q:v 3 "frames_540/${f%.jpg}.png"
done

# === 4. Use as backgrounds with dark overlay in Cairo render ===
# In the render loop:
# 1. Paint background frame
# 2. Apply gradient overlay: for i in range(H): alpha = 0.2 + (i/H) * 0.5
#    (top is lighter so titles visible, bottom darker so subtitles readable)
# 3. Draw title + karaoke subtitles on top
```

## Background Quality Notes

| Source | Logo/Watermark | Can Use? | Fix |
|--------|---------------|:--------:|-----|
| News/military channels | "GÓC NHÌN THẾ GIỚI", "Hình ảnh minh họa", "Nguồn: Reuters" | ✅ | Dark overlay (alpha 0.2-0.7) hides them sufficiently |
| TV news clips | VTV/QPVN logo corner, news ticker bottom | ✅ | Crop/zoom to avoid ticker, dark overlay for corner logo |
| Documentary/info | Minimal or none | ✅ | Best quality — no overlay needed |
| Vlog/nature | None | ✅ | Pristine, but rarely relevant for news topics |

## Performance

- 10 frames × 2 sec extraction each = ~20s
- Resize to 540x960: ~10s
- Total: ~30s GPU-free, $0
- Compare with Pixverse AI video: 8 clips × 10s = ~$0.04-3.60, 2 min wait

## When This Approach Fails

- Videos with constant face close-ups (no usable background frames)
- Videos with heavy text overlays across whole frame (e.g. slide presentations)
- Videos shorter than target TTS duration (need more frames than available)

Fall back to paper texture or gradient background + Cairo text only.
