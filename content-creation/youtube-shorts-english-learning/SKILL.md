---
name: youtube-shorts-english-learning
description: "60-second YouTube Shorts teaching English vocabulary to Vietnamese learners. Free pipeline: edge-tts Jenny (US) for narration, PixVerse V6 (via Nous Portal) or Pexels stock for background visuals, ffmpeg assembly. $11.88 RPM niche with 21x growth."
version: 1.0.0
author: Quan Vu
---

# YouTube Shorts — English Learning (Tiếng Anh cho người Việt)

## Overview

Create 60s vertical shorts (1080×1920) teaching one English word per short to Vietnamese learners. Faceless format — text overlays + background video + voiceover.

**Niche data (2026):** $11.88 RPM, $18-22 CPM, 21x growth, only 10K competing channels.

**Cost rule:** Present cost table before ANY production. Default to $0 (free pipeline). Only escalate to PixVerse or paid assets if user explicitly approves.

## Production Options

| Approach | Quality | Speed | Cost | When to use |
|----------|:-------:|:-----:|:----:|-------------|
| CapCut mobile app | ⭐⭐⭐⭐⭐ | Fast | $0 | Final production — user edits voice + bg + text |
| ffmpeg + PixVerse bg | ⭐⭐⭐ | Medium | $0.0053/short | Quick test with AI backgrounds |
| ffmpeg + solid color | ⭐⭐ | Fast | $0 | Draft / proof of concept only |

## Script Format (for 60s short)

Write 8-12 lines (~300 chars) to fill 60s of TTS:

```
Word intro (5s) → Pronunciation (5s) → Meaning in VN (5s) → Example (10s)
→ Explanation (15s) → Pronunciation tip (10s) → Practice (10s)
```

Example for "Nevertheless":
```
1. Today's word is: Nevertheless.           # 3s
2. Nevertheless. /nev-er-thuh-les/          # 5s  
3. It means 'in spite of that'.             # 5s
4. In Vietnamese: Tuy nhien.                # 4s
5. Example: It was raining. Nevertheless I went out.  # 8s
6. Use this word to show contrast.          # 5s
7. It is more formal than 'but'.            # 5s
8. Three syllables: never-the-less.         # 5s
9. Practice: She was tired. Nevertheless she finished.  # 8s
10. See you tomorrow!                       # 3s
                                            # Total: ~50s
```

## Voiceover (edge-tts, FREE)

Use **en-US-JennyNeural** (warm US female) — best for English teaching. Rate=-5% for clear pacing.

```python
import asyncio, edge_tts
text = open('script.txt').read()
tts = edge_tts.Communicate(text, 'en-US-JennyNeural', rate='-5%')
asyncio.run(tts.save('voice.ogg'))
```

**TTS duration:** ~10-12 chars produce ~1s of speech. To fill 60s, write 500-700 chars.

## Background Visuals

### Option A: PixVerse AI (paid, $0.0053/short)
Generate a 540p 9:16 clip matching the word's theme:
```
prompt="Person sitting at desk thinking, thoughtful expression, soft office lighting"
video_generate(aspect_ratio="9:16", duration=10, resolution="540p")
```

**Pitfall:** PixVerse clips have NO audio stream. When assembling, use explicit `-t` instead of `-shortest`:
```bash
ffmpeg -y -stream_loop 5 -i bg.mp4 -i voice.ogg \
  -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,drawtext=text=Nevertheless:fontfile=/path/to/font.ttf:fontcolor=white:fontsize=64:x=(w-text_w)/2:y=h/2-80:box=1:boxcolor=black@0.5:boxborderw=15[v]" \
  -map '[v]' -map '1:a' -c:v libx264 -crf 28 -preset ultrafast -c:a aac -b:a 64k \
  -t 12 short.mp4
```

### Option B: Solid color background (FREE, draft only)
```bash
ffmpeg -f lavfi -i "color=c=darkblue:s=1080x1920:d=15:r=24" ...
```

The user questioned "Làm bằng ffmpeg à?" — solid-color shorts look amateur. Use only for rapid prototyping.

### Option C: Pexels stock video (FREE, better quality)
Download portrait-orientation stock clips from Pexels matching the word theme:
```bash
curl -s -H "Authorization: $KEY" \
  "https://api.pexels.com/videos/search?query=person+thinking+office&per_page=1&orientation=portrait" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['videos'][0]['video_files'][0]['link'])"
```

## ffmpeg Drawtext Pitfalls

- **Percent sign `%`:** In drawtext, `%` is a format specifier. Escape with `\%` (Python `'\\%'`). Safest: write "percent" instead.
- **Vietnamese Unicode:** Requires explicit `fontfile=`. DejaVuSans.ttf on Termux works: `/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf`.
- **No special chars in text values:** Avoid `$`, `#` in text= — use simple words only.
- **Hex colors:** Use `0xRRGGBB` not `#RRGGBB`. Or just use named colors (`white`, `yellow`).

## Example: 5-Word Batch Script

Store words in a Python list and loop:
```python
WORDS = [
    ('Nevertheless', 'office+person+thinking', [...]),
    ('Comfortable', 'relaxing+chair+home', [...]),
]
for i, (word, query, lines) in enumerate(WORDS, 1):
    # Generate TTS → download bg → assemble → output s{i}.mp4
```

Each short takes ~20-30s to generate on Termux. Batch 5 in ~2 min.

## Delivery

Copy finished shorts to Downloads and send via Telegram MEDIA: path. Each short is 100KB-2MB (fits Telegram 50MB limit easily):

```bash
cp ~/english-shorts/s{1..5}.mp4 /storage/emulated/0/Download/
```

## References

- `references/word-list-vietnamese.md` — Pre-written English vocabulary words with Vietnamese translations, pronunciation tips, and example sentences. Each entry fills a 30-60s short.
- `references/pixverse-prompts.md` — Pixverse prompt templates for English-learning backgrounds (thinking, working, studying, relaxing scenes). 
