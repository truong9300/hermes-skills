# VOX-Style Short Video Production Pipeline

Create motion graphics explainer videos (VOX / Vox Borders style) using **Python Pillow + ffmpeg + Edge TTS** — no video editing software needed. Runs entirely on Termux Android.

## Pipeline Overview

```
Script → Edge TTS (voiceover) → Python Pillow (1080x1920 frame-by-frame animation) → ffmpeg (stitch frames + audio → MP4)
```

## When to Use

- Short explainer videos (30-60s, 9:16 portrait for Shorts/Reels)
- Kinetic typography (animated text with backgrounds)
- No budget — no After Effects, no Premiere, no CapCut
- No GPU — runs on CPU (Pillow rendering)

## Components

| Component | Tool | Notes |
|-----------|------|-------|
| Script | Plain text | 150-200 words for 40s video |
| Voiceover | Edge TTS | Free, English/Vietnamese/Japanese |
| Frame animation | Python Pillow | 1080x1920 per frame, ~30fps |
| Video assembly | ffmpeg | libx264 + AAC audio |
| Background images | Pexels OR Pillow gradient | **Pexels free API key** see below |

## Script Structure (60s)

Hook (3s) → Key idea 1 (6s) → Key idea 2 (6s) → ... → Punchline (4s) → CTA (3s)
Each scene: ~3-5s with a single strong statement + subtitle.

## Key Design Elements (VOX Style)

- Dark gradient background with animated grid lines
- Gold/yellow accent (VOX brand color: ~#FFC832)
- Bold white text for main statements, gray for subs
- Kinetic typography — text slides/fades in with easing
- Progress bar at bottom (film-style)
- Subtle particle effects (floating dots, lines)
- **Word-by-word subtitle** — current word highlighted in gold, past words dimmed (matches voiceover timing)

## Font Paths

Termux Android:
```python
FONT = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
```

**PITFALL — Font loading kills performance:** `ImageFont.truetype(FONT, size)` is called once per frame by default. Pre-load fonts as globals BEFORE the render loop. Moving font loading outside the loop can double render speed.

```python
# GOOD — load once globally
try:
    TF = ImageFont.truetype(FONT, 50)   # scene title font
    SF = ImageFont.truetype(FONT, 40)   # subtitle font
except:
    TF = SF = ImageFont.load_default()

def render_frame(fn):
    draw.text((x, y), text, font=TF, ...)  # uses pre-loaded font
```

## Voiceover (Edge TTS)

```python
import asyncio, edge_tts
tts = edge_tts.Communicate(script_text, "en-US-JennyNeural")
asyncio.run(tts.save("voiceover.ogg"))
```

Get duration: `ffprobe -i voiceover.mp3 -show_entries format=duration -v quiet -of csv=p=0`

## Word-by-Word Subtitle Sync

For proper subtitle timing, calculate approximate word boundaries from total duration:

```python
words = script.split()
total_words = len(words)
frames_per_word = TOTAL_FRAMES / total_words

word_times = []
for i, w in enumerate(words):
    ws = int(i * frames_per_word)
    we = int((i + 1) * frames_per_word)
    word_times.append((ws, we, w))
```

In each frame, find visible words and the current (active) word. Render past words dimmed, current word highlighted in gold:

```python
visible = [w for ws, we, w in word_times if fn >= ws]
current = ""
for ws, we, w in word_times:
    if ws <= fn < we: current = w; break

caption = " ".join(visible)
idx = caption.rfind(" " + current)
before, after = (caption[:idx], current) if idx >= 0 else ("", caption)

# Draw subtitle background bar
draw.rounded_rectangle([30, bar_y, W-30, bar_y+100], 10, fill=(0,0,0,160))
# Past words (dim)
draw.text((60, bar_y+28), before, fill=(*GRAY, 180), font=SF)
# Current word (gold highlight)
draw.text((60 + bw + 8, bar_y+28), after, fill=(255,200,50,255), font=SF)
```

## Pexels Background Images (Free API)

**Getting images:** Pexels API is free. Search by keyword, download portrait orientation images:

```python
import requests, urllib.request

PEXELS_KEY = "your-free-api-key"
headers = {"Authorization": PEXELS_KEY}

# Search
r = requests.get(f"https://api.pexels.com/v1/search?query=artificial+intelligence&per_page=1&orientation=portrait",
    headers=headers)

# Download (use requests with Referer header to avoid 403)
photo = r.json()["photos"][0]
url = photo["src"]["large"]  # or "medium" for smaller files
img_data = requests.get(url, headers={
    "User-Agent": "Mozilla/5.0 (Linux; Android 14)",
    "Referer": "https://www.pexels.com/"
}).content
with open("bg.jpg", "wb") as f: f.write(img_data)
```

**PITFALL — Pexels direct URLs 403:** The Pexels photo URLs returned by the API expire or have hotlink protection. `urllib.request.urlretrieve()` fails with HTTP 403. Use `requests.get(url, headers={"User-Agent": "...", "Referer": "https://www.pexels.com/"})` instead.

**Pre-darkening:** Apply gradient overlay once during load (not per frame) for readability:

```python
for p in bg_paths:
    img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    # Pre-darken once — per-frame overlay is 10x slower
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dark)
    for i in range(H):
        alpha = int(60 + 100 * (i / H))  # darker at bottom
        dd.line([(0, i), (W, i)], fill=(0, 0, 0, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), dark).convert("RGB")
    preloaded.append(img)
```

## Performance Optimization (Critical for Termux)

Rendering 1170 frames at 1080x1920 on a phone CPU can take 7+ minutes. Key optimizations:

### 1. Render at Half Resolution, Upscale in ffmpeg

Render at 540x960 instead of 1080x1920 — **4x fewer pixels, ~4x faster**. ffmpeg upscales back:

```python
W, H = 540, 960  # half res during render
# ... render all frames ...

# In ffmpeg: add -vf scale=1080:1920
cmd = ["ffmpeg", ..., "-vf", "scale=1080:1920", ...]
```

**Result:** 16.7 fps (540p) vs 2.8 fps (1080p) on SM-A245F. Total time drops from ~7 min to ~2 min.

### 2. Pre-load Fonts (See "Font Paths" above)

### 3. Pre-darken Backgrounds (See "Pexels" above)

### 4. Avoid Per-Frame `draw.rounded_rectangle()` with Alpha

The `rounded_rectangle` + alpha fill creates a new surface internally. For the subtitle background bar, use a simple RGBA overlay once if possible.

### 5. Minimize `img.copy()` Calls

Each frame makes a `preloaded[bg_idx].copy()` — this is a full pixel copy. If you only need a fresh draw surface, consider using a single `ImageDraw.Draw(img)` on a shared Image instance and clearing it per frame with a fast fill instead.

### Render Performance Comparison

| Configuration | Resolution | fps | Time (1170 frames) |
|--------------|-----------|-----|--------------------|
| Gradient background + text only | 1080x1920 | 6.5-7.5 | ~2.5 min |
| Pexels bg + darken (pre-loaded) | 540x960 | 2.8 | ~7 min |
| Pexels bg + word subtitles | 540x960 | 2.8 | ~7 min |
| Pexels bg + per-frame zoom | 540x960 | 0.9 | ~20 min ❌ |
| No zoom, pre-darkened | 540x960 | 2.8 | ~7 min |

## Frame Rendering Approach

- Canvas: 1080x1920 portrait (9:16) — or 540x960 for speed, upscale in ffmpeg
- FPS: 30
- Scene-based timing: [(start_sec, end_sec, main_text, sub_text, accent), ...]
- Per-frame: find current scene → calculate eased progress → render background → draw text with animation
- Shared easing function: `ease_out_cubic(t) = 1 - (1-t)^3`
- Text: slide up + fade in (y offset tapers to 0, alpha ramps to 255)

## ffmpeg Assembly

```python
cmd = ["ffmpeg", "-y", "-framerate", "30", "-i", "frame_%05d.png",
       "-i", "voiceover.mp3", "-c:v", "libx264", "-crf", "20",
       "-preset", "fast", "-c:a", "aac", "-shortest",
       "-pix_fmt", "yuv420p", "output.mp4"]
```

For upscaled renders (540p → 1080p):
```python
cmd = ["ffmpeg", "-y", "-framerate", "30", "-i", "frame_%05d.png",
       "-i", "voiceover.mp3", "-c:v", "libx264", "-crf", "20",
       "-preset", "fast", "-vf", "scale=1080:1920",
       "-c:a", "aac", "-shortest", "-pix_fmt", "yuv420p", "output.mp4"]
```

## Limitations

- No smooth scene transitions (xfade is complex with per-frame rendering)
- Complex particle systems (>100 particles) slow Termux to <1 fps
- Pexels direct image URL downloads may 403; use `requests.get()` with proper headers
- Font must exist at the given path; Pillow raises OSError if not found
- Vietnamese TTS: Edge TTS quality is poor for VN; use OpenAI TTS instead
- `draw.text(anchor="mm")` requires Pillow 8.0+ — check version on Termux
