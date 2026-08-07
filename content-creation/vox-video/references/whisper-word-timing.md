# Whisper Word-Level Timing for Karaoke

When Edge TTS does not provide word-level timestamps (only `SentenceBoundary` events), use **OpenAI Whisper** as a reverse-STT pipeline: generate the TTS audio → transcribe it with Whisper (word_timestamps=True) → extract exact `{word, start, end}` → use for pixel-perfect karaoke sync.

## Setup

```bash
source /root/voxenv/bin/activate
pip install openai-whisper
# Downloads tiny model (~150MB) on first use
```

## Usage

```python
import whisper

model = whisper.load_model('tiny')  # ~150MB, runs CPU-only on VPS
result = model.transcribe('audio.mp3', language='vi', word_timestamps=True)

# result['segments'][i]['words'] = [
#     {'word': ' Hoa', 'start': 0.0, 'end': 0.5, 'probability': 0.65},
#     {'word': ' An', 'start': 0.5, 'end': 0.7, 'probability': 0.25},
#     ...
# ]
```

## Timing Data Structure

Each word entry is a dict with:
- `word`: The transcribed word (may include leading space — strip with `.strip()`)
- `start`: Float seconds from audio start
- `end`: Float seconds
- `probability`: Confidence 0-1

## Advantages over SentenceBoundary-only approach

| Method | Error | Granularity |
|--------|:-----:|:------------|
| Equal partition (scene-level) | ~1-2s | Scene |
| SentenceBoundary + equal per-word | ~0.2s | Sentence |
| **Whisper word-level** | **~0.05s** | **Word** |

## Limitations

- **Whisper tiny model may mis-transcribe** specialized terms (proper names, non-Vietnamese words). Cross-check text against original.
- **First word timing edge case:** Whisper often assigns `start=0.0` to the first word due to silence detection quirks. Add 0.1s manual offset if first word flash is too brief.
- **Probability < 0.3** indicates low confidence. Skip or use equal-time fallback for that word.
- **Memory:** Whisper tiny uses ~500MB RAM during transcription, 150MB model on disk. Large model variants (small, medium) require more.
