## Vietnamese TTS Comparison

| Voice | Duration (130 words) | Quality | How to use |
|-------|---------------------|---------|------------|
| **vi-VN-NamMinhNeural** (male) | ~46s | ✅ Natural, preferred | `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')` |
| **vi-VN-HoaiMyNeural** (female) | ~48s | ✅ Good alternative | Same API, different voice ID |
| **Default Edge TTS** (auto-detect) | ~54s | ❌ Wrong intonation | Used by `text_to_speech` tool — avoid for Vietnamese |

**IMPORTANT:** The Hermes `text_to_speech` tool does NOT let you select a specific voice. For Nam Minh, use the `edge-tts` Python package directly:

```python
import asyncio, edge_tts

async def gen():
    communicate = edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')
    await communicate.save('output.mp3')
asyncio.run(gen())
```

**Duration check:** After generating, always run `ffprobe` to get exact duration and recalculate frame count:
```bash
ffprobe -i output.mp3 -show_entries format=duration -v quiet -of csv=p=0
TOTAL_FRAMES = int(duration * 30)  # at 30fps
```
