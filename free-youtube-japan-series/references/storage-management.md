# Storage Management on Android Termux

## Problem: No space left on device

When copying large video files (~500MB) to `/storage/emulated/0/Download/`, the copy fails with "No space left on device" if the Android storage is nearly full.

## Diagnosis

```bash
df -h /storage/emulated/0/
```

This shows available space. If <1GB free, large video copies will fail.

## Cleanup strategy

### 1. Remove raw stock clips (biggest space hog)

After a video is assembled and verified, delete the raw Pexels clips:
```bash
# Before: ~1.3GB for 4 videos
rm -rf ~/japan-channel/stock-v2/v2_aokigahara/   # raw 8K clips: 848MB!
rm -rf ~/japan-channel/stock-v2/v3_food/
rm -rf ~/japan-channel/stock-v2/v4_zen/
```

### 2. Remove intermediate assembly files

```bash
rm -f ~/_tmp/au_video.mp4 ~/_tmp/au_concat.mp4
```

### 3. Remove test/duplicate renders

```bash
rm -f ~/japan-channel/hidden-japan-sleep-*-test.mp4
rm -f ~/japan-channel/hidden-japan-sleep-*-16x9.mp4
rm -f ~/japan-channel/*-preview.mp4
rm -f ~/japan-channel/*-tg.mp4
rm -f ~/japan-channel/*-sm.mp4
```

### 4. Remove review frames

```bash
rm -rf ~/japan-channel/_frames/
```

### Typical recovery

| Before | After | Freed |
|:------:|:-----:|:-----:|
| 1.3 GB | 98 MB | ~1.2 GB |

Enough to copy videos to Downloads for upload.

## Prevention

- Run `df -h` before any large `cp` to Downloads
- Compress videos before copying if space is tight:
  ```bash
  ffmpeg -y -i large.mp4 -c:v libx264 -crf 28 -preset ultrafast -c:a aac -b:a 64k small.mp4
  # 498MB → ~137MB (incomplete on Termux, needs longer encode)
  ```
- The compression approach is slow on ARM/Termux.
- The compression approach is slow on ARM/Termux. For immediate delivery, prefer deleting temp files first.
