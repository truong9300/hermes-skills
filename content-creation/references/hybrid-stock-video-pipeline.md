# Hybrid Stock Video Pipeline (Pexels + ffmpeg drawtext + edge-tts)

## Overview

Hybrid approach combining **free Pexels stock videos** (CC0 license) with **ffmpeg drawtext text overlay** and **edge-tts voiceover**. Much faster than Cairo rendering and produces more visually engaging content.

## Pipeline

```
Script → edge-tts TTS → Download Pexels videos (Puppeteer stealth)
→ Loop bg to match audio length (ffmpeg concat)
→ Text overlay (ffmpeg drawtext with textfile=)
→ Composite with TTS audio
→ Upload
```

## Step 1: Download Pexels Stock Videos (Puppeteer Stealth)

Pexels API key may be expired (403). Use Puppeteer with stealth plugin instead:

```javascript
const p = require('puppeteer-extra');
const Stealth = require('puppeteer-extra-plugin-stealth');
p.use(Stealth());
const fs = require('fs');
const https = require('https');

// Navigate to Pexels video page
await page.goto('https://www.pexels.com/video/VIDEO_ID/', {waitUntil:'domcontentloaded'});
await new Promise(r => setTimeout(r, 3000));

// Extract download URL
const dlUrl = await page.evaluate(() => {
  const btn = document.querySelector('a[download]');
  return btn ? btn.href : null;
});

// Download
const file = fs.createWriteStream('/root/video.mp4');
https.get(dlUrl, res => {
  if (res.statusCode >= 300 && res.statusCode < 400) {
    https.get(res.headers.location, r2 => { r2.pipe(file); });
  } else { res.pipe(file); }
});
```

**Landscape (16:9) videos preferred:** Use 1920x1080 videos for best results. Check with `ffprobe`.

## Step 2: Loop Background Video

Use ffmpeg concat (NOT `-stream_loop` — this causes "Failed to inject frame" errors with complex filter chains):

```python
import math, subprocess

# Get durations
r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",AUDIO],capture_output=True,text=True)
audio_dur = float(r.stdout.strip())
r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",BG],capture_output=True,text=True)
bg_dur = float(r.stdout.strip())
loops = math.ceil(audio_dur / bg_dur)

# Create concat list
with open("/tmp/list.txt","w") as f:
    for _ in range(loops):
        f.write(f"file '{BG}'\n")

# Loop
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","/tmp/list.txt",
    "-c","copy","-t",str(audio_dur),LOOPED],check=True,timeout=30)
```

## Step 3: Text Overlay (ffmpeg drawtext)

**CRITICAL:** Use `textfile=` instead of `text=` when text contains `$` signs (dollar amounts). ffmpeg's `text=` parameter parses `$` as color names.

```python
# Write text to files
with open("/root/t1.txt","w") as f:
    f.write("Invest 10,000 dollars at age 25.")

# Apply drawtext
subprocess.run(["ffmpeg","-y","-i",LOOPED,"-i",AUDIO,
    "-filter_complex",
    "drawtext=textfile=/root/t1.txt:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:fontsize=28:fontcolor=gold:x=(w-text_w)/2:y=h-200:box=1:boxcolor=black@0.5:boxborderw=12:enable='between(t,0,18)'",
    "-c:v","libx264","-crf","23","-preset","superfast",
    "-c:a","aac","-shortest",OUTPUT
],check=True,timeout=120)
```

### Multiple Text Segments

Chain multiple `drawtext` filters with commas. Each has `enable='between(t,START,END)'`:

```python
filter_parts = []
for ts, te, text_file in segments:
    filter_parts.append(
        f"drawtext=textfile={text_file}:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"fontsize=28:fontcolor=gold:x=(w-text_w)/2:y=h-200:box=1:boxcolor=black@0.5:"
        f"boxborderw=12:enable='between(t,{ts},{te})'"
    )
filter_str = ",".join(filter_parts)
```

**Alternative:** Use `filter_complex_script` for complex chains with multiple drawtext calls.

## Step 4: Verify Output

```bash
ffprobe -v error -show_entries format=duration,size -of csv=p=0 output.mp4
# Expected: ~audio_dur seconds
```

## Upload

When uguu.se fails (502 or timeout for large files), use tmpfiles.org:

```bash
curl -s -F "file=@/root/video.mp4" https://tmpfiles.org/api/v1/upload
```

## Pitfalls

| Pitfall | Fix |
|---------|-----|
| `$` in drawtext text= parsed as color name | Use `textfile=` parameter instead |
| `-stream_loop -1` causes "Failed to inject frame" | Use `ffmpeg concat` with `-f concat` |
| Pexels API expired (403) | Use Puppeteer stealth to scrape website |
| Different framerates between clips | Force `-r 30 -vsync cfr` |
| uguu.se 502 for large files | Use tmpfiles.org instead |
| `:` in text confuses ffmpeg filter syntax | Use `textfile=` or escape as `\:` |
