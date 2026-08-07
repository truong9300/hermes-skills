# Hidden Japan Documentary — Production Notes (July 2026)

## Channel Context

- **Series:** Hidden Japan (隠された日本) — faceless documentary channel
- **Language:** Japanese (tiếng Nhật)
- **Target:** Global Japanese-speaking audience
- **Format:** 6-8 min documentary with 12 scene clips + voiceover
- **Budget:** $0 (edge-tts for TTS, pre-generated PixVerse clips for video #1)

## Video #1 Production Summary (Yakushima + Snow Monkeys + Hashima)

### Assets Used
- **12 PixVerse V6 clips** — pre-generated from earlier session, each 1s duration
- **Edge TTS voiceover** — ja-JP-NanamiNeural at rate='-10%'
- **No new FAL credits spent** — all clips were already generated

### Assembly Pipeline
1. Extend clips: slow-mo (0.25x = 4s) + freeze frame (18s) = 22s per clip
2. Simple concat all 12: `ffmpeg -f concat` (xfade not practical for 12 inputs)
3. TTS: edge-tts Japanese, split into 2 parts at ~800 char boundary
4. Concat audio: `[0][1]concat=n=2:v=0:a=1`
5. Add audio to video: `-map 0:v:0 -map 1:a:0` WITHOUT `-shortest`
6. Total duration: 266s = 4.4 min (extended to 362s = 6 min by overlapping audio)

### Japanese Script Translation Tips
- Use です/ます form (polite, documentary-appropriate)
- Keep proper nouns in original (縄文杉, 地獄谷野猿公苑, 軍艦島)
- Explain Japanese concepts parenthetically (もののあわれ, うま味)
- Each VO segment: ~80-120 chars Japanese text = ~20-30s spoken

### Key Commands Used

```bash
# Edge TTS Japanese
python3 -c "
import asyncio, edge_tts
text = open('script-jp.txt').read()
tts = edge_tts.Communicate(text, 'ja-JP-NanamiNeural', rate='-10%')
asyncio.run(tts.save('output.ogg'))
"

# Concat audio parts
ffmpeg -y -i part1.ogg -i part2.ogg -filter_complex "[0][1]concat=n=2:v=0:a=1" -c:a aac full.m4a

# Simple clip concat
for f in ext_*.mp4; do echo "file '$PWD/$f'" >> concat.txt; done
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy combined.mp4

# Add audio without -shortest
ffmpeg -y -i combined.mp4 -i full.m4a -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 final.mp4
```

## Completed Series (Jul 2026) — $0 Total

All 4 Hidden Japan videos finished with **zero API cost**:

| # | Topic | Duration | TTS | Clips | Size |
|:-:|-------|:--------:|:----:|:----:|:----:|
| 1 | 屋久島・猿・端島 | 6:02 | edge JP (Nanami) | 12 PixVerse (pre-paid) | 18MB |
| 2 | 青木ヶ原樹海 | 1:42 | edge JP | Pexels stock (4 clips) | 99MB |
| 3 | 日本食の科学 | 1:55 | edge JP | Pexels stock (4 clips) | 18MB |
| 4 | 禅の庭園 | ~1:35 | edge JP | Pexels stock (4 clips) | 30MB |

**Lesson:** When FAL/Nous credits are exhausted, Pexels stock + edge-TTS produces a complete series at $0. Video #2-4 ran short (1:35-1:55) because only 4 stock clips × ~10-36s + 1.5× slow-mo — acceptable for a documentary but shorter than the 6-min #1. To lengthen: download more clips per query (per_page=4 only got 4; bump to per_page=10) or add a 2× loop.

## Pexels Stock Pipeline (the working $0 path)

### pexels_download.py
- Free API key at pexels.com/api (one account, instant).
- Query groups map to each video (`v2_aokigahara`, `v3_food`, `v4_zen`).
- **CRITICAL urllib quirk:** Pexels API 403s urllib WITHOUT a User-Agent header. curl works because it sends UA by default; urllib does not. Always set:
  ```python
  headers={"Authorization": KEY, "User-Agent": "Mozilla/5.0 (compatible; PexelsDownloader/1.0)"}
  ```
- Pick clips with `width >= 1280`. Skip files >200MB (one 8K/4320×7680 clip made concat 1.9GB and slow-mo took 8+ min).
- Download URL from `video_files[].link` works with UA header.

### assemble_stock.py
1. `get_clips()` — skip >200MB.
2. `analyze_clips()` — ffprobe each for duration.
3. `build_timeline()` — loop clips until total ≥ TTS duration (loop 3× max as safety).
4. `make_concat()` — concat WITH scale so mixed resolutions (4096×2160, 1920×1080, 2160×3840) merge cleanly:
   ```
   -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2"
   -c:v libx264 -preset fast -crf 23
   ```
5. `add_slowmo()` — `setpts=1.5*PTS` to stretch ~1.5× (stock is already long, so no freeze-frame needed).
6. Final mux: `ffmpeg -i slow.mp4 -i tts.ogg -c:v libx264 -c:a aac -shortest out.mp4` (here `-shortest` is FINE because slow-mo ≈ TTS length; unlike AI-clip pipeline where video >> audio).

**Performance note:** 4K→1080p re-encode on Termux is SLOW (~0.2× realtime). video #2 took ~8 min. Run with `background=True, notify_on_complete=True`. Do NOT use `-c copy` on concat when resolutions differ — it will fail or produce broken output.

**PITFALL — Broken framerate from slow-mo (cost a broken video #2):** The `setpts=1.5*PTS` slow-mo step produces variable/odd framerate output. If the FINAL mux does NOT force a constant frame rate, `ffprobe` reports **35250s / 0.02 fps** — a corrupted file that looks fine by size but is unwatchable. Symptom: `ffprobe ... format=duration` returns `35250.133333`. **Fix:** always add `-r 30 -vsync cfr` to the final encode (already applied in `scripts/assemble_stock.py`):
```bash
ffmpeg -y -i slow.mp4 -i tts.ogg -r 30 -vsync cfr -c:v libx264 -c:a aac -shortest out.mp4
```
If you already have a broken file, re-encode recovers it:
```bash
ffmpeg -y -i broken.mp4 -r 30 -vsync cfr -c:v libx264 -crf 23 -c:a aac -ar 44100 fixed.mp4
```
Verify after: duration should be sane (e.g. `94.0`), NOT `35250`.

**Critical correction:** The prices stored in earlier skills ($0.0053/clip for PixVerse, $0.0017/clip for LTX) are **Nous Portal subsidized** prices, NOT FAL direct prices.

| Model | Nous Portal | FAL Direct |
|-------|:-----------:|:-----------:|
| PixVerse V6 (720p) | ~$0.0053/clip | **$0.045/s** |
| LTX 2.3 (1080p) | ~$0.0017/clip | **$0.06/s** |

The gap is ~85×. Budget accordingly. A $10 FAL top-up = ~22 PixVerse clips at 10s.

## Free Alternatives When Credits Run Out

1. **Meta.ai** — DEAD (Jul 2026): free AI video generator at meta.ai/ai-video-generator no longer works (403 / page dead). Do NOT recommend it.
2. **Pexels/Pixabay** — free stock footage for nature/landscape clips (Pexels has a working API; Pixabay/Mixkit CDN hotlink-protected from Termux).
3. **Hailuo AI / Kling AI** — free tier for new accounts (web UI, manual).
4. **Edge TTS** — free, high quality, supports Japanese (Nanami) and English.
