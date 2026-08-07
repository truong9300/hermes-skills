# Karaoke Video Pipeline

Music + synchronized lyrics, no TTS voice.

## Use Case
User provides music file + lyrics text → video with karaoke-style highlighted lyrics synced to the music.

## Workflow

```
Music (MP3) + Lyrics → ffmpeg extract duration → Cairo render (lyrics display) → ffmpeg stitch → compress
```

## Key Differences from Voice-Over Videos

| Feature | Normal Video | Karaoke |
|---------|-------------|---------|
| Audio | TTS voice (Edge TTS) | Music only (no voice) |
| Timing | Whisper word timing on voice | Equal partition (no voice to transcribe) |
| Duration | Set by TTS audio | Set by music duration |
| Layout | Text in bottom third | Text in center, larger font |
| Visual | Product-focused | Lyric-focused, elegant dark theme |

## Layout Design

- Dark gradient background (deep blues/purples)
- **Center of screen**: lyrics, 6+ lines visible at once
- **Highlight color**: gold/yellow `rgb(1, 0.7, 0.1)` for current word
- **Unheard text**: dim white `rgba(0.7, 0.7, 0.7, 0.3)`
- **Top**: song title + progress bar
- **Bottom**: scene transition indicator
- **Optional**: decorative particles (small dots), gradient accents

## Scene Structure by Song Section

| Section | Treatment |
|---------|-----------|
| Intro | Slow fade in, minimal text |
| Verse | 4-6 lines per scene, neutral accent |
| Chorus | Brighter color, slightly larger font, emotional peak |
| Bridge | Dimmed, reflective tone |
| Outro | Fade out, single lines centered |

Accent color palette (cycle through sections):
```python
palettes = [
    (0.60, 0.20, 0.20),  # Deep red
    (0.20, 0.40, 0.60),  # Blue
    (0.40, 0.20, 0.50),  # Purple
    (0.60, 0.35, 0.15),  # Brown
    (0.20, 0.50, 0.40),  # Teal
    (0.50, 0.20, 0.30),  # Rose
]
```

## Word Timing

Without a voice track, use **equal partition**:
```python
words = text.split()
word_duration = scene_duration / len(words)
current_word = int((current_time - scene_start) / word_duration)
```

This is ~0.5s accurate per word — good enough for karaoke. For better sync, use beat detection (bpm/onset detection via librosa) but that requires significantly more RAM and CPU.

## Scene Configuration Format

```python
sections = [
    (start_sec, end_sec, "lyrics text\nmultiple lines", palette_idx),
    ...
]
```

Line wrapping: max 24 chars per line, max 6 lines visible, auto-ellipsis for overflow.

## Performance: Long Songs (7+ min)

A 7-minute song at 30fps = 12,600 frames. On 2GB VPS (1 CPU):

- Render speed: ~1-3 fps
- Total time: **1-2 hours**
- Frame storage: ~600MB (PNG frames)
- Output size: ~9MB (compressed x264)

**Strategy:** Render overnight in background with `notify_on_complete=true`.

## ffmpeg Assembly

```bash
# Stitch frames + music
ffmpeg -y -framerate 30 -i frames/frame_%05d.png -i music.mp3 \
  -c:v libx264 -crf 24 -preset ultrafast \
  -vf "scale=1080:1920" -c:a aac -shortest -pix_fmt yuv420p output.mp4

# Compress for delivery
ffmpeg -y -i output.mp4 -c:v libx264 -crf 30 -preset fast \
  -c:a aac -b:a 64k -movflags +faststart small.mp4
```

**PITFALL:** Without `-shortest`, ffmpeg pads silent audio beyond the music's duration to match remaining frames. Always use `-shortest`.
