---
name: youtube-niche-sticker-book
description: "Complete workflow for building a faceless sticker book / paper doll dress-up YouTube channel using AI (Flux character gen + ffmpeg/p5.js animation + OpenAI TTS) for English/global market"
version: 1.0.0
author: Hermes Agent
---

# YouTube Niche — Sticker Book / Paper Doll Dress-Up

## Overview

Build a faceless YouTube channel in the sticker book / paper doll dress-up niche. This is a **completely different workflow** from documentary channels — uses character + asset generation (Flux) + digital animation (ffmpeg/p5.js/Manim) instead of PixVerse video clips.

**Proven market:** Chun DIY Sticker Show (551K subs, **$9.7K/month** estimated AdSense, +79K subs/month). English/global. Near-zero competition for AI-generated content.

## Why This Niche Works with AI

| Factor | Physical Sticker Book | AI-Generated |
|--------|:--------------------:|:------------:|
| Cost per video | $5-15 (new book) | **$0.07-0.10** |
| Unique characters | Limited by available books | **Unlimited** (generate your own) |
| Outfit variety | Fixed per book | **Unlimited** (generate on demand) |
| Scalability | 1 video/book | **50-200 videos** for same cost |
| Copyright risk | Uses licensed characters (Disney etc.) | **None** (original characters) |
| Language markets | One language | **Any** (via TTS + text overlay) |

## Market Research Summary

### Best Market: English / Global (Target This First)

| Channel | Subs | Revenue | Growth |
|---------|:----:|:-------:|:------:|
| **Chun DIY Sticker Show** | 551K | $9.7K/mo | +79K subs/mo, 120M views/mo |
| Various smaller channels | 5-80K | — | Open field, no dominant player |

**CPM:** $2.50-6.00 if positioned as "ASMR / satisfying / relaxing" (NOT "Made for Kids")

### Secondary: Japan (higher CPM $11.58, active 3D sticker trend 2026)
### Tertiary: Indonesia (blue ocean, low competition, lower CPM)

See `references/sticker-book-niche.md` (English) and `references/sticker-book-niche-asia.md` (Japan/Asia) in the `content-creation` umbrella skill for full market data.

## Infrastructure

No special tools needed beyond what Hermes provides:
- **Flux 2 Klein** via `image_generate` — character design + sticker outfits ($0.006/image)
- **OpenAI TTS** via `text_to_speech` — voiceover (free via Nous Portal)
- **ffmpeg** via `terminal` — cross-fade animation + audio mixing
- **p5.js / Manim** (optional) — advanced dress-up animations
- **YouTube Audio Library** — ASMR sounds + background music

## Production Workflow

### Step 1: Character Design (Flux 2 Klein)

Generate a unique princess/character base. This is your channel's BRAND ASSET — use the same character across all videos.

```
image_generate(prompt="Kawaii princess paper doll character, full body, standing pose, cute anime style, white base, big sparkly eyes, long brown hair, ready for dress-up, digital art, clean lines")
```

**PITFALL:** Always generate the character in the SAME style and same pose. Flux seed repetition helps. Save the seed. If the style drifts, the dress-up illusion breaks.

### Step 2: Generate Stage Progression Images

Generate the character in progressive dress-up stages. For a 5-stage demo video:
1. **Blank base** (no clothes/accessories)
2. **+ Dress** (pink ball gown, elegant)
3. **+ Crown** (golden tiara)
4. **+ Shoes** (crystal slippers)
5. **+ Final accessory** (pearl necklace, fully dressed)

Each stage must use the SAME character pose and style. Flux prompts should only differ in what clothing/accessories are described.

**Cost:** 5 images × $0.006 = $0.03 per demo video
**For full video (10-15 outfits):** 10-15 images × $0.006 = $0.06-0.09

### Step 3: Animation with ffmpeg Crossfade

Fastest production approach — no code needed:

```bash
# 1. Create 5-second segments from each image
for i in 1 2 3 4 5; do
  ffmpeg -y -loop 1 -i "0${i}-image.png" -c:v libx264 -t 5 -pix_fmt yuv420p \
    -preset ultrafast -crf 28 \
    -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2" \
    "seg_${i}.mp4"
done

# 2. Concat with crossfade (xfade filter)
ffmpeg -y \
  -i seg_1.mp4 -i seg_2.mp4 -i seg_3.mp4 -i seg_4.mp4 -i seg_5.mp4 \
  -filter_complex "\
    [0][1]xfade=transition=fade:duration=1:offset=4[v01];\
    [v01][2]xfade=transition=fade:duration=1:offset=8[v02];\
    [v02][3]xfade=transition=fade:duration=1:offset=12[v03];\
    [v03][4]xfade=transition=fade:duration=1:offset=16[v04]" \
  -map "[v04]" -c:v libx264 -preset ultrafast -crf 24 -pix_fmt yuv420p \
  video-nosound.mp4

# 3. Add TTS audio (⚠️ NEVER use -shortest — see Notes & Pitfalls)
ffmpeg -y -i video-nosound.mp4 -i voiceover.mp3 \
  -c:v copy -c:a aac -b:a 128k \
  -map 0:v:0 -map 1:a:0 video-final.mp4

# 4. Add text labels (drawtext)
ffmpeg -y -i video-final.mp4 \
  -vf "drawtext=text='Outfit 1: Pink Dress!':fontfile=/path/to/font.ttf:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=10:x=(w-text_w)/2:y=h-120:enable='between(t,0,5)'" \
  -c:v libx264 -preset ultrafast -crf 24 -c:a copy \
  video-labeled.mp4
```

**PITFALL:** If TTS audio is LONGER than the video, extend the final frame by appending a still segment:
```bash
ffmpeg -y -loop 1 -i last-frame.png -c:v libx264 -t <extra_seconds> -pix_fmt yuv420p \
  -preset ultrafast -crf 24 final-hold.mp4
# Then concat original + hold, then add audio
```

### Step 3b: Advanced Animation (p5.js) — Optional

For more sophisticated animations (sticker peel effects, sparkle trails, interactive feel):

1. Write an HTML page with p5.js canvas
2. Animate sticker elements flying in from edges, snapping onto character
3. Use CCapture.js to record canvas frames to video
4. Or screen-record via ffmpeg (Android: `am start` an app that plays the HTML, use screenrecord)

### Step 4: Voiceover (TTS)

Generate via OpenAI TTS through Nous Portal:

```python
text_to_speech(
    text="Meet Princess Lily! Let's start with a beautiful pink dress! ...",
    output_path="voiceover.mp3"
)
```

**Voice recommendation:** "nova" — young female, energetic, warm. Suitable for sticker/dress-up content.

**Script style:** Short, excited sentences. Describe each outfit's color, style, and accessories. Use phrases like "how cute!", "amazing!", "perfect!"

### Step 5: ASMR Sound Effects

Essential for this genre (increases watch time and differentiates from pure AI slideshow):
- **Sticker peeling sound:** FreeSound.org or YouTube Audio Library
- **Page turning / paper sounds**
- **Gentle background music:** lofi / kawaii / chillhop from YouTube Audio Library
- Mix with ffmpeg: `ffmpeg -i video.mp3 -i asmr.mp3 -filter_complex "[0:a][1:a]amix=inputs=2:duration=first" output.mp3`

### Step 6: Thumbnail

Use Flux to generate the character in the final/fanclest outfit:
```
image_generate(
    prompt="POV: YouTube thumbnail of kawaii princess in full royal outfit, pink dress, crown, surrounded by sparkles and sticker elements, bold text space",
    aspect_ratio="landscape"
)
```

## Cost per Video

| Component | Images | Unit Cost | Total |
|:---------|:------:|:---------:|:-----:|
| Character base | 1 | $0.006 | $0.006 |
| Outfit stages | 10-15 | $0.006 | $0.06-0.09 |
| Animation | — | $0 | $0 |
| TTS voiceover | — | $0 (Portal) | $0 |
| ASMR sounds | — | $0 | $0 |
| Thumbnail | 1 | $0.006 | $0.006 |
| **Total** | | | **$0.07-0.10** |

## COPPA Strategy (Critical)

**⚠️ If marked "Made for Kids":** CPM drops 50-70% due to no targeted ads. This is the #1 profitability risk.

**Correct strategy:**
- Do NOT mark content as "Made for Kids"
- Position as "ASMR / satisfying / relaxing dress-up" for a general audience
- Title: "Satisfying Sticker Book Dress Up ASMR" not "Sticker Book for Kids"
- Thumbnails: aesthetic, not childish/cartoon
- Description: focus on relaxation, satisfaction, creativity
- This is how Chun DIY Sticker Show does it ($9.7K/month)

## YouTube Policy Risk (Inauthentic Content)

YouTube's July 2025 "Inauthentic Content" policy targets mass-produced AI slideshows. **Mitigation:**
- Do NOT make pure AI image slideshows
- Add ASMR sound effects (peeling, paper, tapping)
- Add smooth crossfade animations (not jarring cuts)
- Add text overlays with outfit descriptions
- Consider adding a real human element (e.g., record yourself peeling 1 sticker for the intro)
- Variable video length (not exactly 8:00 every time)

## Video Format

- **Length:** 5-10 minutes (8+ min recommended for mid-roll ads)
- **Aspect ratio:** 16:9 (landscape) for long-form
- **Vertical:** 9:16 (portrait) for Shorts — even cheaper to produce
- **Format:** "X Outfits for Princess [Name]!" — showcase 10-15 sticker outfits
- **Outro:** Final reveal of fully dressed character + Subscribe CTA

## SEO Keywords (English)

```text
sticker book ASMR
paper doll dress up
satisfying sticker video
kawaii dress up
princess sticker book
relaxing sticker ASMR
paper doll outfit ideas
sticker book for adults
cute sticker compilation
dress up doll video
```

## Revenue Projections (Conservative)

| Milestone | Monthly Views | RPM | Revenue | Timeline |
|:---------:|:------------:|:---:|:-------:|:--------:|
| Launch | 5-10K | — | $0 | Month 1 |
| Early traction | 50-100K | $1.50 | $75-150 | Month 2-3 |
| Growing | 200-500K | $1.80 | $360-900 | Month 3-5 |
| Scaling | 1-2M | $2.00 | $2,000-4,000 | Month 5-8 |
| Chun DIY level | 10M+ | $2.20 | $22,000+ | 6-12 months |

## Production Approaches Compared

Two approaches were tested this session. The PIL Composite approach is the only acceptable one for pixel-perfect results.

| Approach | Quality | Cost | Render Speed | Accuracy |
|----------|:-------:|:----:|:------------:|:--------:|
| **A: PIL Composite (recommended)** | Polished | $0.06/video | ~4.65 fps | ✅ Exact |
| **B: PixVerse V6 clips** | Organic look | $0.08/video | Fast | ❌ Imprecise |

### Approach A: PIL Composite (Recommended)
Python/PIL compositing with animated vector hand cursor, piped to ffmpeg via rawvideo. Reference: `paper-doll-sticker-studio > scripts/stickerbook-v4.py`.

**Workflow:** Gen Flux assets (book bg, princess base, 6-8 stickers) → PIL animation piped to ffmpeg → post-render slow-mo → add TTS (omit `-shortest`).

**Render Performance (Android Termux):** CPU-bound at ~4.65 fps. To reach 5+ min: render 160s at 12fps (1920 frames, ~7 min real time), then post-slow-mo `setpts=1.67*PTS` → ~267s (4.5 min). Use `timeout 510 python3` to stay within Hermes 600s limit.

**PITFALL — Temp file bloat:** Never save individual frames as PNGs (6900 frames × 1MB = 7GB!). Always pipe frames directly to ffmpeg via rawvideo.

### Approach B: PixVerse V6 (Why It Fails)
PixVerse text-to-video has fatal positioning errors (necklace too large, shoes misaligned, items clip through character). User explicitly rejected this.

**PITFALL — Daily quota:** HTTP 402 after ~6-8 PixVerse clips/day via Nous Portal. Model switching requires `hermes tools` interactive TUI — CLI `config set` is cached at session start and does NOT take effect until restart.

**PITFALL — FAL pricing vs Nous Portal pricing:** All prices listed in this skill ($0.0053/clip PixVerse, $0.0017/clip LTX) are **Nous Portal subsidized rates**, NOT FAL direct rates. Direct FAL pricing is ~85× higher ($0.045/s for PixVerse 720p). A $10 FAL top-up buys ~22 clips, not 1887. Keep `use_gateway: true` to benefit from subsidized pricing.

## Free TTS: Edge TTS (Alternative to OpenAI)

When OpenAI TTS credits are depleted or when targeting non-English markets, use **Edge TTS** — completely free, no API key required, quality on par with OpenAI for major languages.

### Setup

```bash
pip install edge-tts
hermes config set tts.provider edge
hermes config set tts.use_gateway false   # REQUIRED — edge is local, must disable gateway
```

**PITFALL — use_gateway:** Edge TTS silently fails with "No audio was received" if `tts.use_gateway` is `true`. The tool tries to route through Nous Portal gateway which doesn't know how to handle local providers. Always set `use_gateway: false` alongside `provider: edge`.

### Japanese Voice

Edge TTS has excellent Japanese support — better than OpenAI TTS for Japanese:

| Voice | Name | Best for |
|-------|------|----------|
| 🇯🇵 Nanami (female) | `ja-JP-NanamiNeural` | Documentary, narration, elegant content |
| 🇯🇵 Keita (male) | `ja-JP-KeitaNeural` | News, explanation, serious content |

Use `rate='-10%'` for documentary pacing (slower, more natural).

```python
import asyncio, edge_tts
text = open('script.txt', encoding='utf-8').read()
tts = edge_tts.Communicate(text, 'ja-JP-NanamiNeural', rate='-10%')
asyncio.run(tts.save('output.ogg'))
```

### English Voices

| Voice | Name | Best for |
|-------|------|----------|
| 🇺🇸 Jenny (female) | `en-US-JennyNeural` | Warm, friendly — sticker/dress-up content |
| 🇺🇸 Guy (male) | `en-US-GuyNeural` | Narration, educational |
| 🇬🇧 Sonia (female) | `en-GB-SoniaNeural` | British documentary |

### Vietnamese (Compatibility Note)

Edge TTS Vietnamese quality is significantly worse than English or Japanese. For Vietnamese content, prefer OpenAI TTS or a dedicated Vietnamese TTS model.

## Notes & Pitfalls

- **CRITICAL — -shortest pitfall:** NEVER use ffmpeg `-shortest` when combining long video (4+ min) with short voiceover (1.5 min). It truncates video to audio length. Always omit `-shortest`.
- **CRITICAL — Render timeout strategy:** PIL→ffmpeg pipe on Android Termux is CPU-bound at ~4.65 fps. Never target full duration at 15fps (3945 frames = ~14 min, exceeds 600s timeout). Strategy: render 160s at **12fps** (1920 frames, ~7 min real time), then post-render slow-mo `setpts=1.67*PTS` → ~267s (4.5 min). Use `timeout 510 python3 script.py` to stay within Hermes limit.
- **Temp file bloat:** Never save individual animation frames as PNGs (6900 frames × 1MB = 7GB!). Always pipe frames directly to ffmpeg via rawvideo (`Image.tobytes()` → subprocess stdin).
- **TTS caps (OpenAI):** OpenAI TTS hard limit = 4096 chars. Split at sentence boundaries under 3800 chars. Edge TTS has no practical limit.
- **Character consistency:** Always use the same seed and style reference for Flux generations. Drift kills the dress-up illusion.
- **PixVerse V6 quota:** ~6-8 clips/day via Nous Portal (HTTP 402). Model switching requires `hermes tools` interactive TUI, NOT `hermes config set` (which is cached at session start and ignored).
- **Copyright:** Always create ORIGINAL characters. Never use Disney, Sanrio, etc.
- **Batch production:** Generate ALL outfit images for a week in one Flux batch. Animate all in one ffmpeg batch.
- **Delivery to Android:** Use `am start` to open folder for CapCut import. TTS delivered via Telegram (Scoped Storage blocks audio writes to Movies/).
