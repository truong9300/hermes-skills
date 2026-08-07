# Review a generated video without "watching" it

The agent has no direct mp4 playback. To verify visual content matches the script, extract representative frames and vision-inspect them.

## Recipe

```bash
cd <project>
mkdir -p _frames

# Extract N frames at even intervals (here: 5s, 30s, 60s, 90s for a ~95s video)
ffmpeg -y -i video-02-aokigahara.mp4 -frames:v 1 -ss 00:00:05 _frames/f1.jpg 2>/dev/null
ffmpeg -y -i video-02-aokigahara.mp4 -frames:v 1 -ss 00:00:30 _frames/f2.jpg 2>/dev/null
ffmpeg -y -i video-02-aokigahara.mp4 -frames:v 1 -ss 00:01:00 _frames/f3.jpg 2>/dev/null
ffmpeg -y -i video-02-aokigahara.mp4 -frames:v 1 -ss 00:01:30 _frames/f4.jpg 2>/dev/null
```

Then call `vision_analyze` on each frame with a question like:
"Describe this frame — does it match a Japan documentary about <topic>? Any visible Japanese text/subtitles?"

## What this caught (session example)
Video #2 script described the dense Aokigahara "Sea of Trees" forest, but Pexels query `mount fuji forest` returned lake/Kawaguchi establishing shots of Mt Fuji instead. Frame extraction + vision revealed the mismatch before upload. Fix: use specific queries (see pexels-queries.md) and re-download.

## Also verify
- Duration matches TTS: `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 video.mp4` (should be ~narration seconds, NOT 35000).
- Audio track present (ffprobe stream=0:a).
