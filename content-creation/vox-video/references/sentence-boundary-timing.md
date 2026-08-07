# Sentence Boundary TTS Sync — Edge TTS Word-Level Timing

Edge TTS does NOT export word-level timestamps (no `WordBoundary` events — only `audio` and `SentenceBoundary` exist). To sync subtitles more accurately than equal-time-per-scene:

## Technique
1. Generate audio with one `Communicate` instance
2. Stream boundaries with a **second, fresh** `Communicate` instance
3. Divide equally per word within each sentence boundary

```python
import edge_tts, asyncio, json
text = "Câu thứ nhất. Câu thứ hai. Câu thứ ba."
async def gen():
    await edge_tts.Communicate(text, 'vi-VN-NamMinhNeural').save('audio.mp3')
    sentences = []
    c = edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')  # MUST be separate instance
    async for event in c.stream():
        if event['type'] == 'SentenceBoundary':
            sentences.append({
                'offset': event['offset'],      # microseconds from start
                'duration': event['duration'],   # microseconds
                'text': event['text']
            })
    return sentences
sentences = asyncio.run(gen())
```

## Word Timing from Sentence Boundaries
```python
for si, (sent_text, title) in enumerate(script):
    sb = sentences[si]
    sent_start = sb['offset'] / 10000000
    sent_dur = sb['duration'] / 10000000
    words = sent_text.split()
    per_word = sent_dur / len(words)
    for wi, w in enumerate(words):
        ws = sent_start + wi * per_word
        word_timing.append((ws, ws+per_word, w, si))
```

## Why Two Communicate Instances?
`.save()` consumes the internal stream. After save, `.stream()` raises `RuntimeError: stream can only be called once.` Create a second instance with same text+voice.

## Limitations
- Word timing within a sentence is equal partition (~0.1-0.2s error) — fine for VOX style.
- Sentence boundaries accurate to ~50ms.
- Vietnamese compound words (`str.split()`) match Edge TTS syllable timing.
