# Vox-Story Pipeline Integration (July 2026)

## Overview

Using the `vox-story` pipeline (segment → voice → images → render) with **free tools**:
- **segment**: Pure Python (keep as-is)
- **voice**: `edge-tts` thay ElevenLabs
- **timing**: Word-based timing thay faster-whisper align (tiết kiệm disk space)
- **images**: `image_generate` tool (FLUX 2 Klein 9B) — ~$0.02/image
- **render**: ffmpeg Ken Burns + audio mux

## Timing Calculation (No Whisper)

Thay vì dùng faster-whisper align (cần ~3GB disk cho model large-v3), tính timing từ word count:

```python
total_words = sum(s["words"] for s in segments)
total_dur = tts_duration_seconds
wps = total_words / total_dur
cur = 0.0
for s in segments:
    dur = s["words"] / wps
    s["start"] = round(cur, 3)
    s["end"] = round(cur + dur, 3)
    s["duration"] = round(dur, 3)
    cur += dur
```

Độ chính xác: ~0.1-0.3s lệch — chấp nhận được cho Ken Burns video.

## Pipeline Steps

```bash
# 1. Setup project
mkdir -p projects/<slug>/ projects/<slug>/audio/ projects/<slug>/images/
cp config.json projects/<slug>/
# dán script vào projects/<slug>/script.txt

# 2. Segment
python3.11 run.py segment --slug <slug>

# 3. Voice (dùng edge-tts thủ công)
cat projects/<slug>/script.txt | edge-tts --voice en-US-JennyNeural --file - --write-media projects/<slug>/audio/voice.wav

# 4. Timing (script riêng, không dùng align)
python3 calc_timing.py --slug <slug> --dur $(ffprobe -v error -show_entries format=duration -of csv=p=0 projects/<slug>/audio/voice.wav)

# 5. Images — gen bằng image_generate tool (FLUX 2)
# Làm thủ công từ Hermes agent, download về:
curl -sL -o projects/<slug>/images/seg_001.png "https://v3b.fal.media/files/.../file.png"

# 6. Update manifest với image filenames
python3 update_images.py --slug <slug>

# 7. Render (cần tắt burned subtitles trong config)
python3 run.py render --slug <slug>

# 8. Final pass (nếu render step bị interrupt)
ffmpeg -y -i projects/<slug>/out/video_silent.mp4 \
  -i projects/<slug>/audio/voice.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -shortest \
  projects/<slug>/out/final.mp4
```

## Config Changes

```json
{
  "render": {
    "burn_subs": false,    // tắt subtitle để tránh lỗi
    "music": ""            // không dùng nhạc nền
  }
}
```

## faster-whisper Python Version Issue

Trên VPS Ubuntu (lowendviet), `pip install faster-whisper` cài vào **python3.11**, nhưng `python3` mặc định là 3.10.

**Fix:** Dùng `python3.11` thay vì `python3`:
```bash
python3.11 run.py align --slug roanoke
```

hoặc kiểm tra:
```bash
which python3.11 && python3.11 -c "import faster_whisper; print('OK')"
```

Nếu disk < 3GB, dùng model `tiny` thay `large-v3`:
```json
{
  "align": {
    "model": "tiny",
    "language": "en",
    "compute_type": "int8",
    "device": "cpu"
  }
}
```

## Cost

| Item | Cost | Notes |
|------|------|-------|
| edge-tts voice | $0 | Free |
| FLUX 2 images (13 scenes) | ~$0.26 | ~$0.02/image via Nous sub |
| ffmpeg render | $0 | Free |
| **Total 2-min video** | **~$0.26** | |

## See Also

- `vox-story` original pipeline (referenced in `../references/vox-story/`)
- `pexels-puppeteer-download.md` — cách tải stock video free
