# TikTok Affiliate Video Pipeline

Full pipeline to create TikTok Shop affiliate videos at near-zero cost.

## Workflow

```
1. Find trending product (pipiads.com, TikTok Creative Center)
2. Get product image from TikTok link (bypass CAPTCHA)
3. (Optional) Generate FLUX product image for better visuals
4. (Optional) Generate AI video via Pixverse V6
5. Write script → Edge TTS (Nam Minh)
6. Cairo render with karaoke overlay
7. Stitch with ffmpeg → publish
```

## Step 1: Get Product Image from TikTok

TikTok product links (vt.tiktok.com shortlinks) have a CAPTCHA gate. Bypass by reading the `og:image` meta tag from the static HTML:

```python
# Using Playwright
await page.goto(shortlink_url, timeout=10000, wait_until='domcontentloaded')
html = await page.content()
import re
match = re.search(r'og:image.*?content="([^"]+)"', html)
if match:
    img_url = match.group(1)
    # Upgrade to full-res: replace '260:260' with 'origin-jpeg' in URL
    img_url = img_url.replace('resize-webp:260:260', 'origin-jpeg')
```

The `og:image` is in the page's static HTML head before any CAPTCHA runs. No need to solve CAPTCHA.

**PITFALL:** TikTok CDN URLs have a strict Referer check. Use `Referer: https://www.tiktok.com/` header when downloading.

## Step 2: FLUX Product Image (Optional)

Generate a clean product image when TikTok image is low quality:

```
image_generate(prompt="high-end skincare product bottle, white background, studio lighting, luxury packaging")
```

~$0.03/image via Nous subscription.

## Step 3: AI Video from Product Image (Pixverse V6)

Animate the product image into a short video:

```
1. Upload image to temp host (uguu.se)
2. video_generate(image_url=..., duration=5, model="fal-ai/ltx-2.3-22b/image-to-video")
```

Actual cost: ~$0.025/5s (Pixverse V6 via Nous gateway).

**PITFALL:** The video_generate tool auto-routes to Pixverse V6 for image-to-video even when LTX is specified. LTX 2.3 image-to-video endpoint exists but the Nous gateway routes image-to-video requests to Pixverse.

**PITFALL:** Local file paths don't work — image must be at a public HTTPS URL. Upload to uguu.se (temporary, no auth needed):
```bash
curl -s -F "files[]=@image.jpg" https://uguu.se/upload | python3 -c "import json,sys; print(json.load(sys.stdin)['files'][0]['url'])"
```

## Step 4: Script & TTS

Keep scripts short (15-20s): hook → problem → solution → features → CTA.

**User preference:** NEVER include price. Use "LINK Ở BIO" or "MUA NGAY" instead.

**Voice:** `vi-VN-NamMinhNeural` — Vietnamese male voice. Edge TTS, free.

## Step 5: Cairo Render with Karaoke

Use Cairo (cairocffi) for text overlay, not ffmpeg drawtext. Cairo supports unicode, gradients, multi-line layout.

**Frame dimensions:** 540×960 (half-1080p, enough for TikTok, renders 4× faster).

**Scene structure per video:**
- 4-5 scenes, each 4-5s
- Each scene: title bar (top) + karaoke lyrics (bottom third) + progress bar + product image overlay (corner)

**Karaoke word timing (two approaches):**

| Method | Accuracy | Speed | Setup |
|--------|----------|-------|-------|
| **Equal partition** | ~0.5s error | Fast | Built-in |
| **Whisper word timing** | ~0.05s error | +5-10s per video | Needs whisper installed |

**Whisper word timing approach (recommended for karaoke):**
```python
import whisper
model = whisper.load_model('tiny')  # 72MB, fast on CPU
result = model.transcribe('audio.mp3', language='vi', word_timestamps=True)
for segment in result['segments']:
    for word in segment['words']:
        print(f"  {word['word']}: {word['start']:.2f}s → {word['end']:.2f}s")
```

**Edge TTS SentenceBoundary timing (faster, no Whisper):**
```python
import edge_tts, asyncio
async def get_timing():
    sentences = []
    async for msg in edge_tts.Communicate(text, voice).stream():
        if msg['type'] == 'SentenceBoundary':
            sentences.append((msg['text'], msg['offset'], msg['duration']))
    return sentences
```

Then divide each sentence's duration equally among its words.

**PITFALL:** Edge TTS `save()` and `stream()` cannot be called on the same Communicate object. Use two separate instances:
```python
c1 = edge_tts.Communicate(text, voice)
await c1.save('audio.mp3')
c2 = edge_tts.Communicate(text, voice)
async for m in c2.stream():
    ...
```

**Karaoke mode (no TTS voice, only music + lyrics):**
- Skip TTS generation entirely
- Use equal partition for word timing (or beat detection)
- Music file serves as audio track
- Shorter per-word display time needed since user reads, not listens

## Step 6: ffmpeg Assembly

```bash
ffmpeg -y -framerate 30 -i frames/frame_%05d.png -i audio.mp3 \
  -c:v libx264 -crf 22 -preset ultrafast \
  -vf "scale=1080:1920" -c:a aac -shortest -pix_fmt yuv420p output.mp4

# Compress for delivery (<50MB for Telegram)
ffmpeg -y -i output.mp4 -c:v libx264 -crf 30 -preset fast \
  -c:a aac -b:a 64k -movflags +faststart small.mp4
```

**PITFALL:** If using `-shortest` with a ~20s audio file, the video cuts to audio duration. This is correct behavior. For karaoke mode (no TTS), set video duration to match the music.

## Performance on VPS (LowendViet: 2GB RAM, 1 CPU)

| Task | Time |
|------|------|
| Edge TTS generation | ~3-5s |
| Cairo render (600 frames) | ~2-5 min |
| ffmpeg stitch + compress | ~30-60s |
| Total per video | ~3-6 min |

**PITFALL:** Cairo render on 1 CPU is slow (~1-3 fps). For long videos (7-min karaoke), 12,000+ frames → ~1.5 hours. Use `background=true` with `notify_on_complete=true` and check frame count periodically.

## Product Research Sources

- **pipiads.com/tiktok-top-ads/tiktok-top-ads-vietnam/** — Weekly updated top 10 trending TikTok ads in Vietnam
- **ads.tiktok.com/business/creativecenter/inspiration/topads/** — TikTok Creative Center Top Ads
- Check brands with high ad impressions and "Mua ngay" CTA for affiliate potential

## Brand Assets (FLUX Image Prompts)

Best-selling affiliate categories (July 2026):
- **Skincare** (Vaseline, La Roche-Posay, CeraVe) — Vietnamese derma-cosmetic brands
- **Men's grooming** (Philips Norelco) — shavers, trimmers
- **Kids' books** — brain development, early education
- **Fashion** — dresses, accessories
