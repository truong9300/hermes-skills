# vox-story-free Pipeline — Reference

## Overview
Adapted from [vox-story](https://github.com/...), replaces all paid APIs with free alternatives.

## Changes from Original

| Module | Original | Free Replacement |
|--------|----------|-----------------|
| voice.py | ElevenLabs ($) | edge-tts (Jenny/Nam Minh) |
| images.py | FLUX/FAL ($) | image_generate (FLUX 2, needs approval) |
| images.py (alt) | FLUX/FAL ($) | Pexels stock (Puppeteer, CC0) |
| prompts.py | Claude ($) | DeepSeek (có sẵn $18) |
| align.py | faster-whisper | Word-count timing (khi disk thấp) |
| render.py | ffmpeg | ffmpeg + subtitles |

## Working Commands (Tested July 2026)

### Quick Pipeline (skip whisper)
```bash
# 1. Segment
python3.11 run.py segment --slug <slug>

# 2. TTS
edge-tts --voice en-US-JennyNeural --file full_script.txt --write-media voice.wav

# 3. Word-based timing (Python script, see SKILL.md)
# 4. Gen images (image_generate tool × N segments)
# 5. Render
python3.11 run.py render --slug <slug>
ffmpeg ... subtitles ... final.mp4

# 6. Upload
curl -F "file=@final.mp4" https://tmpfiles.org/api/v1/upload
```

## Cost Analysis
- FLUX images: ~$0.02/image (via Nous sub)
- 10-13 images per 2-min video: ~$0.20-0.26
- All other steps: $0

## Known Pitfalls
- FLUX URL expires — download immediately
- Python 3.10 vs 3.11 conflict on VPS — use python3.11
- Ken Burns render on 1-core VPS: ~2-3 min for 13 clips
- uguu.se 502/timeout for >30MB → use tmpfiles.org
