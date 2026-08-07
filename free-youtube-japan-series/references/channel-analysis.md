# Competitor Channel Analysis — Japan Documentary / Sleep Niche

Gathered from session research on popular Japan YouTube formats that succeed in the faceless-documentary and sleep-relaxation niches. Use these benchmarks when planning new videos.

## Reference channels

| Channel | Subscribers | Avg Views | Typical Duration | Format |
|---------|:-----------:|:---------:|:----------------:|--------|
| **Scenic Relaxation** | 1M+ | **4.8M/video** | **1h** | 4K footage + calm music, no voiceover |
| **Relaxation Film** | 500K+ | 108K/video | **3.2h** | 8K→4K downscaled, color-graded, meditation music |
| **Sleepless Historian** | 2.3M | 1-3M/video | 2-10h | Static AI images + voiceover + ambient |
| **Boring History Bites** | 500K | 500K+/video | 2-8h | Static images + voiceover, no music |
| **Abroad in Japan** | 2.5M | 500K/video | 20-40 min | Host on camera, travel documentary |

## Key findings

### Format trends

1. **Sleep/relaxation channels** (Scenic Relaxation, Relaxation Film, Sleepless Historian):
   - Very long form: 1-10 hours per video
   - Minimal or no voiceover (music-only is common)
   - Ultra high visual quality claims (4K/8K even when source is 1080p)
   - "Designed for sleep/study" in title and description
   - Descriptions emphasize production process ("color-graded", "8K downscaled")
   - Chapters/markers in description

2. **Documentary/talking channels** (Abroad in Japan):
   - 20-40 minutes standard
   - Host on camera + b-roll
   - Podcast-style episodes common
   - Higher editing complexity

### What works for OUR channel (faceless, $0 budget)

| Factor | Our approach | Why |
|--------|-------------|-----|
| Duration | **30 min - 1h+** | Matches sleep/relaxation format; watch-time optimization |
| Voiceover | **Nanami edge-tts (5 min lead)** | Differentiator from music-only channels; the user confirmed "faceless with voiceover" is the right format |
| Visual style | **Pexels stock + static images** | User said "sleep đâu cần đẹp" — still images are acceptable |
| Background music | **Relaxing Japanese instrumental** | User rejected ambient noise — "sleep phải có nhạc nền" |
| Description | **Japanese SEO + production notes** | Top channels write about their production process |
| Title format | **🇯🇵 Kanji topic - Poetic subtitle \| 隠された日本 \| suffix** | Emoji prefix + kanji = higher CTR in Japan market |

## Duration benchmarks for sleep videos

| Target | Images needed | Encoding time (Termux) | File size (crf 28, ultrafast) |
|--------|:-------------:|:----------------------:|:-----------------------------:|
| 10 min | 8 × 75s | ~3 sec | 8 MB |
| **1 hour** | **8 × 450s** | **~60 sec** | **30-32 MB** |
| 3 hours | 12 × 900s | ~3 min | ~90-100 MB |
| 10 hours | 20 × 1800s | ~10 min | ~300-350 MB |

## Japanese title/description template

Copy-paste this structure for each video:

```
🇯🇵 {Kanji Topic} - {Poetic Subtitle} | 隠された日本 | 睡眠用映像

{Poetic intro in Japanese — 2-3 sentences}

【目次】
0:00 {Section 1}
{timestamp} {Section 2}

{English tags line}

#japan #kanjitopic #sleep #relaxation
```

## Pitfalls

- **Don't estimate the user's Nous Portal balance** — they track it precisely and will correct ~$9.98 → $8.96. Say "Anh vào portal để xem" if asked.
- **Sleep videos don't need beautiful AI clips** — Pexels static images are fine per user preference.
- **Background music must be real (not pink noise)** — the user explicitly rejected generated ambient.
- **Telegram 50MB limit** — 1h sleep slideshow at crf 28 = ~30MB (fits). Adding music → ~85MB (exceeds). Deliver smaller versions or copy to Downloads/.
