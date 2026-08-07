# English Learning Shorts Production

## Batch script template (10 shorts at once)

Use this pattern when the user says "làm 10 shorts":

1. Define `WORDS` list with: (word, phonetic_no_slashes, meaning_no_special_chars, example_sentence, pexels_search_query)
2. Download 10 Pexels portrait images (`orientation=portrait`, use `src['portrait']` for 9:16)
3. Generate TTS via edge-tts (en-US-JennyNeural, rate='-5%')
4. Assemble with ffmpeg:

```python
for idx, (word, phonetic, meaning, example, query) in enumerate(WORDS, 1):
    # TTS
    t = f'{word}. It means {meaning}. {example}.'
    dur = ## get from ffprobe
    
    # ffmpeg command
    cmd = [
        'ffmpeg','-y',
        '-i', img_jpg,
        '-i', f'v{idx}.ogg',
        '-filter_complex',
        f'[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,'
        f'pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,'
        f'drawtext=text={word}:fontfile={FONT}:fontcolor=white:fontsize=72:'
        f'x=(w-text_w)/2:y=h/2-130:box=1:boxcolor=black@0.5:boxborderw=15,'
        f'drawtext=text={phonetic}:fontfile={FONT}:fontcolor=yellow:fontsize=32:'
        f'x=(w-text_w)/2:y=h/2-40:box=1:boxcolor=black@0.5:boxborderw=8,'
        f'drawtext=text={meaning}:fontfile={FONT}:fontcolor=white:fontsize=46:'
        f'x=(w-text_w)/2:y=h/2+40:box=1:boxcolor=black@0.5:boxborderw=10,'
        f'drawtext=text={example}:fontfile={FONT}:fontcolor=white:fontsize=24:'
        f'x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.4:boxborderw=8[v]',
        '-map','[v]','-map','1:a',
        '-c:v','libx264','-crf','28','-preset','ultrafast',
        '-c:a','aac','-b:a','64k','-shortest',
        f's{idx}.mp4'
    ]
```

## Drawtext pitfalls specific to shorts

### 1. AVOID slashes in phonetic text
`text=/never-the-less/` causes ffmpeg parse errors. Use `text=never-the-less` without surrounding slashes.

### 2. AVOID special characters in drawtext
- `%` → causes "Stray %" error. Write "percent" instead.
- `$` → can cause color-value parsing issues. Remove or substitute.
- Vietnamese Unicode → requires explicit `fontfile=` (see above).

### 3. enable=between(t,N,M) syntax
The comma inside the parenthesis is NOT a filter separator — it's the function argument separator. This works correctly. But beware of trailing spaces in multi-line strings that inject `,` + space before a number, which ffmpeg interprets as filter name "2".

## kburns-slideshow tool (installed at ~/kburns-slideshow/)

A dedicated slideshow generator with Ken Burns zoom, crossfade transitions, text overlay animation, and audio beat-sync. Installation and patching for Termux:

```bash
git clone --depth 1 https://github.com/Trekky12/kburns-slideshow.git

# Patch config.json for Termux:
#  ffmpeg: "ffmpeg" (no .exe)
#  ffprobe: "ffprobe" (no .exe)
#  aubio: "" (empty — not available on Termux)
#  sync_to_audio: false

# Patch ImageSlide.py to make pillow_heif optional:
try:
    import pillow_heif
except ImportError:
    pillow_heif = None

# Usage:
echo y | python3 kbvs-cli.py -y \
  -i data/image.jpg \
  -a data/voice.ogg \
  -sd 7 -fd 1 \
  -fps 24 -zr 0.03 \
  -sm pan -zdx center -zdy center -zdz in \
  -S 1080x1920 \
  output.mp4
```

**Limitations:** (1) prompts for user input when audio is shorter than video (`echo y |` workaround). (2) No built-in portrait output for shorts — must set `-S 1080x1920`. (3) aubio beat-sync doesn't work on Termux.
