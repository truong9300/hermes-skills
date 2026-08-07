# English Learning Shorts (Vietnamese to English)

Niche: $11.88 RPM, 21x growth, low competition (OutlierKit Jun 2026).

## Format

| Aspect | Default (Free) | Premium (PixVerse) |
|--------|:--------------:|:------------------:|
| Resolution | 1080x1920 (portrait) | 1080x1920 (portrait) |
| Background | solid darkblue (`color=c=darkblue`) | PixVerse V6 clip + drawtext overlay |
| Duration | 12-15s per word | 12-15s per word |
| Cost/word | $0 | $0.0053 (1 PixVerse clip) |
| Batch (5) | $0 | $0.0265 |

## Voice

| Language | Voice | edge-tts | Rate |
|----------|-------|----------|------|
| English (US) | `en-US-JennyNeural` (warm female) | ✅ free | -5% |
| English (AU) | `en-AU-NatashaNeural` (Australian female) | ✅ free | -5% |

## Script Template (10 lines, ~50-60s)

```
1. Today's word is: {word}.
2. {word}. /{phonetic}/
3. It means {definition or translation}.
4. In Vietnamese: {meaning}.
5. Example: {sentence}.
6. Pronunciation tip: {tip}.
7. Stress: {stress info}.
8. Practice: {practice sentence}.
9. That's your word for today.
10. See you tomorrow!
```

## Word Selection

Pick words that Vietnamese learners commonly mispronounce:
- Transition words: nevertheless, therefore, furthermore, meanwhile
- Silent letters: comfortable (comf-ta-ble, 3 syllables), vegetable (vege-ta-ble)
- /th/ + /z/ clusters: clothes (klohthz)
- Stress placement: develop (de-VE-lop), photograph (PHO-to-graph)

## PixVerse Background Assembly

1. Generate clip: `aspect_ratio=9:16`, `duration=10`, `resolution=540p`
2. PixVerse output is actually 1024x576 landscape — the aspect_ratio is advisory, not enforced
3. Scale + PAD to fit portrait — NEVER crop:
   ```
   scale=1080:1920:force_original_aspect_ratio=decrease,
   pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black
   ```
4. Darken for text readability:
   ```
   colorbalance=rs=-0.3:gs=-0.2:bs=-0.1,hue=s=0
   ```
5. Loop clip to cover TTS duration: `-stream_loop 5`
6. Map TTS as sole audio (PixVerse clips are video-only): `-map '[v]' -map '1:a'`

## Solid-Color Assembly (Free Tier)

```
ffmpeg -y -f lavfi -i color=c=darkblue:s=1080x1920:d=15:r=24 \
  -filter_complex "drawtext=text=Nevertheless:fontfile=/path/DejaVuSans.ttf:fontcolor=white:fontsize=64:x=(w-text_w)/2:y=h/2-80:box=1:boxcolor=black@0.5:boxborderw=15" \
  -i tts.ogg \
  -c:v libx264 -crf 28 -preset ultrafast \
  -c:a aac -b:a 64k -shortest -t 15 \
  short.mp4
```

## Termux Pitfalls (verified in production Jul 2026)

1. **Vietnamese diacritics need explicit fontfile.** Without `fontfile=DejaVuSans.ttf`, characters like ư, ơ, ả fail silently (blank box).
2. **Percent sign `%` in drawtext causes exit code 234.** Never use `%`. Write "percent" or use the word form.
3. **PixVerse clips have NO audio stream.** `ffprobe` shows `codec_type=video` only. Map TTS as the sole audio input — don't try to `amix` without adding `anullsrc`.
4. **Hex colors need `0x` prefix.** `fontcolor=#FFD700` fails; `fontcolor=0xFFD700` or `fontcolor=yellow` works.
5. **Multi-word drawtext strings** need escaping. Safest: use single words for the main display, or test with quotes.
6. **`colorbalance` range:** Values of ±0.3 produce visible darkening. rs=-0.3 (red shadow), gs=-0.2 (green shadow), bs=-0.1 (blue shadow) creates a cool dark tone.
