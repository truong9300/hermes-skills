# Sticker Book Production Session Notes (Jul 2026)

## Approaches Tested & Results

### V1: AI Princess Stages (Failed)
- Generated princess with Flux in 5 progressive dress-up stages
- Cross-fade animation between stages with ffmpeg xfade
- **Problem:** Only 25s, no sticker-book feel, user rejected

### V2: Sticker Flying Animation (Better but wrong)
- PIL composite: book background + sticker sheet + princess
- Sticker "flies" from left sheet to right princess with arc + rotation
- Vector hand cursor approaches and touches sticker
- **Problem:** 3.5 min, lacks realistic sticker peeling, user wanted "real sticker book"

### V3: PixVerse V6 Clips (Promising but inaccurate)
- Text-to-video clips of hands peeling stickers from sheet
- 7 clips × 10s with slow-motion + freeze = 4 min
- **Problem:** Necklace too large, shoes misaligned, items clip through character. PixVerse quota: HTTP 402 after ~7 clips/day. User rejected positioning errors.

### V4: PIL Pixel-Perfect Composite (Best result)
- Same as V2 but with carefully calibrated sticker positions
- Each sticker's destination pixel-matched on the princess
- 6-8 stickers × 6 phases (show→hand→peel→fly→place→sparkle)
- **Result:** 4.5 min, accurate, user accepted but project paused

## Render Performance on Android Termux

| Setting | Frames | Render Time | Real Duration | Notes |
|---------|--------|------------|---------------|-------|
| 15fps + full timing | 3945 | ~14 min ❌ | 263s | Exceeds 600s timeout |
| 12fps + reduced timing | 1920 | ~7 min ⚠️ | 160s | Tight fit, use `timeout 510` |
| **12fps + reduced + slow-mo** | 1920 | ~7 min ✅ | 267s (4.5 min) | Post-render 1.67× setpts |

**Recommended approach:** Animate 160s at 12fps (1920 frames). Post-render slow-motion `ffmpeg -y -i input.mp4 -vf "setpts=1.67*PTS" -c:v libx264 -crf 24 output.mp4` to stretch to 267s (4.5 min). Then add outro freeze + background music to push to 5 min.

**PITFALL:** PIL → ffmpeg rawvideo pipe is CPU-bound. Each frame is PIL compositing 8+ image layers then piping 1280×720×3 = 2.7MB via stdin. This is the bottleneck, not ffmpeg encoding.

## Japanese Documentary Workflow (Hidden Japan Series)

### Language Strategy
- Target audience: Japanese (not English)
- TTS: Edge TTS, voice `ja-JP-NanamiNeural` with `rate='-10%'`
- Scripts translated to natural Japanese documentary style (です/ます form)
- No OpenAI TTS needed — Edge TTS Japanese quality is excellent

### Video #1 Assembly (Yakushima)
- 12 PixVerse clips from earlier session, each only ~1s
- Extended each clip: `setpts=4*PTS,tpad=stop_mode=clone:stop_duration=18` → 22s each
- Simple concat (no crossfade since clips are freeze-heavy)
- Edge TTS total: 362s (6 min) — longer than 266s video, so last frame holds
- Cost: $0 (all assets from existing clips, edge-tts free)

### Voiceover Scripts
- Video #1 (Yakushima): 1697 chars → 362s
- Video #2 (Aokigahara): 409 chars
- Video #3 (Food Science): 422 chars  
- Video #4 (Zen): 410 chars
- All generated with edge-tts ja-JP-NanamiNeural, rate=-10%

## Config Pitfalls Encountered

### TTS Provider Switching
```bash
# CORRECT — set BOTH:
hermes config set tts.provider edge
hermes config set tts.use_gateway false
```
Only setting `provider: edge` without `use_gateway: false` → tool still tries Nous Portal → "No audio was received" error.

### Video Gen Model Switching
```bash
# Does NOT work mid-session:
hermes config set video_gen.model fal-ai/ltx-2.3-22b/text-to-video
```
Tool caches model at session init. Must use `hermes tools` interactive TUI to switch, or start new session. Even `hermes config set` to different model is ignored.

### Edge TTS Installation
```bash
pip install edge-tts
```
Installs edge-tts 7.2.8 with dependencies: aiohttp, aiohappyeyeballs, etc. Test with:
```python
import asyncio, edge_tts
text = "これはテストです。"
async def test():
    tts = edge_tts.Communicate(text, 'ja-JP-NanamiNeural', rate='-10%')
    await tts.save('test.ogg')
    print('OK')
asyncio.run(test())
```
