# Karaoke (No-Voice — Music Only + Lyrics)

For pure karaoke videos: **no TTS voiceover**, just background music + synchronized lyrics on screen. User provides the music file (instrumental preferred) and lyrics. No TTS generation needed.

## Workflow

1. User sends music file + lyrics text
2. Whisper transcribes the audio to get word-level timing (for sync)
3. Render frames with lyrics + karaoke highlight, music as audio track
4. No `-i audio.mp3` input — the music file IS the audio

## Structural Differences from TTS Pipeline

| Stage | TTS pipeline | Karaoke no-voice |
|-------|-------------|-------------------|
| Audio source | edge-tts generated | User-provided music file |
| Timing | SentenceBoundary + Whisper | Whisper-only (word_timestamps=True) |
| Duration calc | From TTS ffprobe | From music ffprobe |
| Ffmpeg audio | `-i audio.mp3 -shortest` | `-i music.mp3 -shortest` |
| Total frames | `int(TTS_duration * FPS)` | `int(music_duration * FPS)` |

## Whisper Transcription for Music

Note: Whisper is optimized for speech, not singing. Transcription accuracy for songs is lower (~60-70%). To mitigate:
- Use `tiny` model for speed; `base` for better accuracy (139MB, ~2x slower)
- Always cross-check against user-provided lyrics
- Falls back to equal-time partition per sentence when Whisper words differ from user's lyrics

```python
import whisper
model = whisper.load_model('tiny')  # or 'base'
result = model.transcribe('music.mp3', language='vi', word_timestamps=True)
```

### Song Identification Pattern (User Sends Audio Without Lyrics)

When user sends a song audio file WITHOUT providing the lyrics:

1. **First attempt:** Transcribe with Whisper tiny (~5-30s for a 7-min song on CPU). If the output is mostly garbled but you can identify the song title by context or repeated phrases, proceed to step 3.

2. **If Whisper is too garbled:** Briefly explain that song transcription is harder than speech, and ask the user to provide the lyrics directly. Do NOT try larger models (base/small) speculatively unless the user explicitly agrees to wait — they take 2-5x longer.

3. **User provides lyrics:** Use the user's exact lyrics text, ignore Whisper's word-level output. For timing, use equal-time partition per line or verse.

4. **Search the web** for the song title if you identify it from Whisper's garbled output — you may find official lyrics faster than asking the user.

**Example from session:** User sent a 7-min Vietnamese war ballad. Whisper tiny returned 70% garbled text but recognizable phrases ("Có một lời hẹn đã đi qua", "Anh nắm tay em") that identified the song. Asked user for lyrics → user provided them → rendered with equal-time per verse.

## Duration Calculation

```python
r = subprocess.run(['ffprobe','-i','music.mp3','-show_entries','format=duration','-v','quiet','-of','csv=p=0'], capture_output=True, text=True)
DURATION = float(r.stdout.strip())
TOTAL_FRAMES = int(DURATION * FPS)
```

No +2s padding needed (no TTS landing) unless the music has a cold ending.

## Karaoke Highlight Algorithm

For music, use **cumulative word count** across all lines rather than per-scene:

```python
# Single large scene for the whole song, or multi-scene by verse
all_words = full_lyrics.split()
wdur = DURATION / len(all_words)
wi = min(int(sec / wdur), len(all_words) - 1)
```

This gives smoother word transitions than per-scene timing when Whisper word counts don't match user's line splits.

## Performance

- 7-minute song = 12,360 frames @ 30fps — takes ~1.5 hours on 2GB VPS (LowendViet 1-core)
- Use background process with periodic polling
- Compress final output: `-c:v libx264 -crf 30 -preset fast -b:a 64k`

## Long Karaoke Render Strategy (Songs >5 min)

For songs >5 minutes, the render can take 1+ hours. Standard `timeout=300` in terminal will NOT be enough. Use this multi-step approach:

### Step 1: Launch render in background (no timeout limit)
```bash
terminal(background=true, notify_on_complete=true, timeout=3600, 
  command="ssh VPS 'cd /project && source venv/bin/activate && python3 render.py 2>&1'")
```

### Step 2: Poll frame count periodically
```bash
# In a separate terminal call:
ssh VPS "ls frames/ | wc -l"
# Compare against TOTAL_FRAMES (e.g. 12373 for 412s @ 30fps)
```

### Step 3: When frame count == TOTAL_FRAMES, stitch with ffmpeg
```bash
ssh VPS "ffmpeg -y -framerate 30 -i frames/frame_%05d.png -i music.mp3 -c:v libx264 -crf 24 -preset ultrafast -vf scale=1080:1920 -c:a aac -shortest -pix_fmt yuv420p output.mp4"
```

### Step 4: Compress for delivery
```bash
ssh VPS "ffmpeg -y -i output.mp4 -c:v libx264 -crf 30 -preset fast -c:a aac -b:a 64k -movflags +faststart small.mp4"
```

### Render Progress Monitoring (workaround for process(wait) timeout clamp)
The `process(action='wait')` call is clamped to 60s regardless of requested timeout. For long renders:
1. Launch with `background=true` + `notify_on_complete=true`
2. Periodically `sleep 120 && ssh VPS "ls frames/ | wc -l"` in a `terminal()` call
3. When frame count stops increasing, check if render process is alive: `ps aux | grep python3 | grep -v grep | grep render`
4. If process died, resume from last frame: modify render script to skip existing frames, or just re-render missing batch
5. Once all frames exist, run ffmpeg in a separate `terminal()` call
