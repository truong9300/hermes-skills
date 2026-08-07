# Whisper Word-Level Timing for Karaoke

## Overview
OpenAI Whisper provides exact word-level timestamps from TTS audio (±0.05s error), enabling pixel-perfect karaoke subtitle sync. Far more accurate than equal-partition timing (which has ~0.5s error).

## Workflow
```
Text → Edge TTS → Audio MP3
                   ↓
              Whisper → [{word, start, end}] → Cairo render
```

## Install & Use
```bash
pip install openai-whisper
python3 -c "
import whisper
model = whisper.load_model('tiny')
result = model.transcribe('audio.mp3', language='vi', word_timestamps=True)
for seg in result['segments']:
    for w in seg.get('words', []):
        print(f'{w[\"word\"].strip()}: {w[\"start\"]:.2f}s - {w[\"end\"]:.2f}s')
"
```

## Map Words to Scenes
```python
scene_word_counts = [len(l['text'].split()) for l in lines]
cumulative = [sum(scene_word_counts[:i+1]) for i in range(len(scene_word_counts))]
for i, (ws, we, word, _) in enumerate(word_timing):
    for si, cum in enumerate(cumulative):
        if i < cum:
            word_timing[i] = (ws, we, word, si)
            break
```

## Performance (2GB CPU VPS)
| Model | Size | 20s audio | RAM | Notes |
|-------|:----:|:---------:|:---:|-------|
| tiny | 72MB | ~5-10s | 300MB | Fast enough for karaoke |
| base | 139MB | ~30-60s | 500MB | Better accuracy for noisy audio |

## Pitfalls
- **FP16 not supported on CPU** — auto-fallback to FP32 (safe warning)
- **First run downloads model** — tiny=72MB, base=139MB
- **Music vocals confuse Whisper** — use instrumental for song karaoke
- **Words have leading space** — strip with `.strip()` before rendering
