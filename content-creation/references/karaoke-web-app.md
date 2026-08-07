# Karaoke Video Creator — Flask Web App

Full-stack web app for creating karaoke videos with word-level timing. Runs on budget VPS (2GB, single core).

## Stack

| Layer | Tool |
|-------|------|
| Backend | Python Flask |
| Rendering | Cairo (`cairocffi`) |
| Voiceover | Edge TTS (`edge-tts`) |
| Word Timing | **Whisper** (`openai-whisper` tiny model, local) |
| Assembly | ffmpeg |
| VPS | Ubuntu 22.04, 2GB RAM |

## Architecture

```
User → Browser → Flask → Edge TTS (audio) → Whisper (word timestamps) → Cairo render (frames) → ffmpeg (video) → Download
```

## Key Features

- **Scenes**: User defines multiple scenes, each with title + text
- **Colors**: Configurable accent + background colors per session
- **Voice**: Edge TTS Vietnamese Nam Minh voice
- **Word Timing**: Whisper tiny model transcribes audio for exact word-level timestamps (~0.05s accuracy)
- **Auto-duration**: ffmpeg probes audio, calculates frame count dynamically
- **Download**: Rendered video served as attachment

## Setup (Ubuntu / Debian VPS)

```bash
# Dependencies
apt install -y ffmpeg python3-pip python3-venv
python3 -m venv venv
source venv/bin/activate
pip install flask pillow cairocffi edge-tts openai-whisper

# App structure
mkdir -p karaoke-app/templates karaoke-app/outputs
```

## Deployment

The app listens on `0.0.0.0:5000`. If the VPS has firewall restrictions, use SSH tunnel or ngrok for external access.

## Limitations

- 7-min song takes ~1.5h to render on 2GB/1-core VPS
- No concurrent render queue — one job at a time
- Whisper tiny = fast but may miss some words in accented speech
- Whisper base (139MB) is more accurate but slower
- Edge TTS timestamp events: only `SentenceBoundary` (no word-level), so Whisper is required for word-accurate karaoke
