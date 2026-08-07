---
name: vox-video
description: "Create VOX-style explainer videos with motion graphics, Pexels backgrounds, voiceover (Edge TTS), sentence-by-sentence subtitles, and particle effects. Python Pillow rendering + ffmpeg assembly."
---

# 🚨 LUẬT CỨNG: KHÔNG DÙNG DỊCH VỤ TRẢ PHÍ 🚨

**Tuyệt đối KHÔNG gọi bất kỳ tool/API nào tốn tiền mà không hỏi user trước.** Bao gồm:
- ❌ `video_generate` (Pixverse/LTX — tốn $)
- ❌ `image_generate` (FLUX — tốn $)
- ❌ `text_to_speech` Hermes tool (có thể dùng OpenAI TTS tốn $)
- ❌ Bất kỳ FAL/Replicate/OpenAI API nào

**Chỉ dùng những thứ FREE 100%:**
- ✅ Cairo/Pillow render (Python, free)
- ✅ `edge_tts` Python → `vi-VN-NamMinhNeural` (free)
- ✅ ffmpeg (free)
- ✅ Ảnh Pexels tĩnh — download từ web browser (free, không cần API key)
- ✅ Gemini Image API (500 free/ngày — chỉ nếu key còn quota)
- ✅ Nhạc nền ffmpeg `anoisesrc` (free)

**Khi Pexels API lỗi (403, hết key):**
KHÔNG tự động chuyển sang AI gen video. Làm theo thứ tự:
1. **yt-dlp tải video YouTube gốc → trích frame làm nền** (free, xem "YouTube Video Clone" section bên dưới)
2. Dùng ảnh Pexels tĩnh + ffmpeg zoom/pan (giống video, free) — download từ web browser, không cần API key
3. Hoặc dùng nền paper texture (paper_cutout style, free)
4. Hoặc nền tối đơn giản + Cairo text overlay (free)
5. **Nếu không có giải pháp free nào khả thi → báo user, hỏi trước khi dùng paid**

# YouTube Video Clone (Giữ hình gốc + Đổi giọng Nam Minh)

## Khi nào dùng

User gửi link YouTube và yêu cầu tóm tắt video gốc, giữ nguyên hình ảnh, thay audio bằng giọng Nam Minh. Video gốc dài 10-30 phút, bản clone ~45-60s.

## Workflow

```bash
# === Bước 1: Tải video YouTube gốc ===
yt-dlp -f "best[height<=480]" -o "original.mp4" "URL"

# === Bước 2: Lấy transcript + viết script tóm tắt ===
# Dùng youtube-transcript-api để lời transcript
# Viết script 60-90s tiếng Việt có dấu đầy đủ

# === Bước 3: Gen Nam Minh TTS ===
edge-tts --voice vi-VN-NamMinhNeural --file script.txt --write-media namminh.mp3
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 namminh.mp3
# → DURATION = 45.2s (ví dụ)

# === Bước 4: Trích frame từ video gốc ===
# Chọn 8-10 timestamp rải đều suốt video (1 frame mỗi 2-3 phút)
ffmpeg -ss 30 -i original.mp4 -vframes 1 frame_01.jpg
ffmpeg -ss 120 -i original.mp4 -vframes 1 frame_02.jpg
# ... cứ thế cho 10 frame

# === Bước 5: Resize frame về 540x960 ===
for f in frame_*.jpg; do
  ffmpeg -i "$f" -vf "scale=540:960:force_original_aspect_ratio=increase,crop=540:960" out_$f
done

# === Bước 6: Render Cairo VOX ===
# Dùng scenes array mapping (start_sec, end_sec, text, title, bg_idx)
# Mỗi scene dùng 1 frame khác nhau làm nền
# Dark overlay gradient: 0.2→0.7 từ top→bottom
# Karaoke word-highlight (màu cam cho từ hiện tại, trắng cho tương lai)
# Progress bar dưới đáy

# === Bước 7: ffmpeg ghép ===
ffmpeg -framerate 30 -i render_frames/frame_%05d.png -i namminh.mp3 \
  -c:v libx264 -crf 22 -preset fast -vf scale=1080:1920 \
  -c:a aac -shortest -pix_fmt yuv420p vox_clone.mp4
```

## Scene Structure Template

```python
scenes = [
    (0, 6, "Câu hook...",    "TITLE 1", 0),   # bg_idx 0
    (6, 9.5, "Nội dung...",  "TITLE 2", 1),   # bg_idx 1
    # ... 8-10 scenes, mỗi scene 4-6s
    (42, 46, "Kết thúc...",  "TITLE N", 9),
]
```

## Notes

- **Video gốc có logo/watermark** — không vấn đề vì dark overlay gradient (alpha 0.2-0.7) đủ che mờ
- **Frame có chữ "Hình ảnh minh họa"** — vẫn dùng được, overlay text nổi trên đó
- **Không cần Pexels API key** — nguồn ảnh là chính video gốc
- **Cost: $0** — yt-dlp + ffmpeg + edge-tts + Cairo đều free
- **Thời gian:** tải 30s, TTS 30s, trích frame 10s, render Cairo ~5-7 phút (tùy độ dài)

# VOX Video Production Pipeline

## When to use

Use when the user wants a video in VOX / Vox Borders / explainer style — kinetic typography, motion graphics, voiceover narration, dynamic backgrounds, sentence-by-sentence subtitles.

## Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| Rendering (standard) | Python Pillow | Frame-by-frame text + graphics — reliable, simple |
| Rendering (fast, vector) | Cairo + `cairocffi` | 3x faster than Pillow, smooth vector graphics, anti-aliased shapes |
| Voiceover | Edge TTS (`edge-tts` pip) | Narration audio — supports Vietnamese voices |
| Photos | Pexels API | Free stock photos (key stored in memory) |
| Paper cutout | Pillow builtins | Procedural paper collage — no API needed |
| Background removal | Pure PIL (edge detection + flood fill) | Cut objects from photos, no numpy needed |
| Oval cutout (fallback) | Pure PIL (ellipse + GaussianBlur) | Gentler alternative — keeps 100% of subject |
| SVG → PNG | `cairosvg` | Render Gemini-generated SVGs to bitmap (pip install cairosvg) |
| Assembly | ffmpeg | Frame-to-video, upscale, audio mux |
| Free AI Images | Google Gemini Image API `gemini-2.5-flash-image` | 500 free images/day via `v1beta/` endpoint |
| AI Product Images | FLUX 2 Klein 9B (image_generate tool, FAL) | ~$0.01-0.03/image via Nous sub — see `references/flux-affiliate-images.md` |
| Bulk AI Images (cheapest) | DeepInfra SDXL Turbo | $0.0002/image ($2/10k) — see `references/deepinfra-image-pricing.md` |
| TikTok Product Extraction | Playwright + URL og_info parsing | Bypass CAPTCHA — see `references/tiktok-url-parsing.md` |
| AI Video Pipeline (FLUX→Pixverse→Cairo) | 3-reference image-to-video | ~$0.05/video 20s — see `references/ai-video-pipeline.md` |\n| AI Video Clone (Host Face Swap) | `references/ai-video-clone.md` | FLUX model → Pixverse talking host → Cairo overlay. ~$0.04/video rebuild. |
| Free Image Hosting for AI Video | `references/free-image-hosting.md` | uguu.se / tmpfiles.org — temp public URLs for FAL gateway |
| VPS Render Strategy | Background poll + batch split + resume | `references/render-restart.md` |
| Background Render Management | Proactive bg+notify+poll for long renders (600–12k+ frames) | `references/background-render-management.md` |\n| Pexels Video Download (API dead) | Puppeteer stealth download + ffmpeg drawtext hybrid | `references/pexels-puppeteer-download.md` |
| Video framework (heavy) | **Remotion** (53.8k ⭐) | Python animation — hard to build on Termux ARM64 |
| Video framework (TS) | **Motion Canvas** (18.8k ⭐) | TypeScript + Canvas — needs browser |
| Arrow annotation | Cairo `move_to/line_to` | Hand-drawn style arrows for paper collage |
| Geography map rendering | `references/map-based-geography-rendering.md` | Simplified US outline, location markers, 60/40 layout for geography facts videos |
| Karaoke (No-Voice, Music Only) | `references/karaoke-no-voice.md` | Pure karaoke — no TTS, music-only, lyrics synced by Whisper |
| TTS reference | `references/vietnamese-tts.md` | Voice comparison, code samples, duration notes |
| Colab notebook | `templates/vox-video-colab.ipynb` | Google Colab render (12GB RAM, x86 CPU) |
| Cross-Fade Image Transitions | `references/cross-fade-transitions.md` | Smooth blend between two bg images mid-scene |
| Sentence Boundary TTS Sync | `references/sentence-boundary-timing.md` | Exact sentence timing from Edge TTS for accurate karaoke |
| Whisper Word-Level Timing | `references/whisper-word-timing.md` | Reverse-STT: transcribe TTS audio for exact word timestamps — ~0.05s accuracy |\n
## Cairo Byte Order Fix (Critical on ARM/Android)

Cairo on little-endian ARM expects BGRA (ARGB32) / BGR (RGB24). PIL outputs RGB/RGBA. **Swap R↔B or red objects appear purple:**

```python
# RGBA → ARGB32
r, g, b, a = pil.split()
argb = Image.merge("RGBA", (b, g, r, a))
# RGB → RGB24  
r, g, b = pil.split()
bgr = Image.merge("RGB", (b, g, r))
```

Always check frame 1 for red/purple swap before full render.

## Engine Comparison

When automatic background removal (edge detection + flood fill) loses parts of the subject, use a generous oval mask instead. Keeps 100% of the subject with a sticker-like look that fits paper collage style.

```python
from PIL import Image, ImageDraw, ImageFilter

def oval_cutout(img_path, size=(350, 350)):
    img = Image.open(img_path).convert("RGB").resize(size, Image.LANCZOS)
    w, h = size
    margin = 15
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([margin, margin, w-margin, h-margin], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=8))
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    return rgba
```

**When to use:** Edge-detection cutout lost subject parts. Oval blends into paper texture naturally — original background inside oval is masked by paper grain overlay.

**Annotation arrow (hand-drawn):** Add this after the scene number circle:
```python
if sp > 0.3:
    ctx.set_source_rgba(*accent_color, 0.7)
    ctx.set_line_width(3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(cx + 35, cy + 5)     # from circle edge
    ctx.line_to(cx + 80, H * 0.40)   # down-right
    ctx.stroke()
    # Arrowhead
    ang = math.atan2(ay2-ay1, ax2-ax1)
    for side in [-0.5, 0.5]:
        dx = ax2 - 12 * math.cos(ang + side)
        dy = ay2 - 12 * math.sin(ang + side)
        ctx.move_to(ax2, ay2); ctx.line_to(dx, dy); ctx.stroke()
```

## Pre-Flight Checklist (MANDATORY before ANY render)

Before writing or running a single line of render code, verify ALL of these:

1. **Vietnamese text has FULL diacritics.** 🚨 THIS IS THE #1 REASON USER CORRECTS YOU. Scan every sentence in the script array. NO non-diacritic shortcuts (e.g. 'Ban dang tim' must be 'Bạn đang tìm'). Non-diacritic text causes: (a) TTS loses Vietnamese intonation, user complains 'giọng không phải Nam Minh'; (b) user corrects you — this happened TWICE in one session and frustrates them. FIX: write the script array with proper diacritics from the start, never add diacritics later."Ban dang tim" → must be "Bạn đang tìm"). Non-diacritic text causes: (a) TTS loses Vietnamese intonation, user complains "giọng không phải Nam Minh"; (b) user corrects you — this happened TWICE in one session and frustrates them. FIX: write the script array with proper diacritics from the start, never add diacritics later.
2. **TTS voice is explicitly `vi-VN-NamMinhNeural`.** Do NOT use `text_to_speech` tool (wrong voice). Use `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')` directly.
3. **Duration check.** After TTS generation, run `ffprobe -i audio.mp3` and recalculate `TOTAL_FRAMES = int(duration_sec * FPS)`. Do NOT hardcode frame count.
4. **Font supports diacritics.** DejaVu Sans and Bangers both support Vietnamese. Verify with a single-frame test before full render.
5. **Auto-calc video duration from TTS.** Always run `ffprobe -i audio.mp3 -show_entries format=duration -v quiet -of csv=p=0` after TTS generation and set `DURATION = float(result) + 2` (2s padding for landing). Do NOT hardcode DURATION — Nam Minh speaks faster than default voice (~18.4s vs ~22s for 50 words), so the video silently cuts off TTS if duration is hardcoded. The user will say "video ngắn hơn giọng đọc làm cụt hứng".
6. **For motion backgrounds:** If compositing Cairo text overlay over Pexels video, remember to add `format=rgba` and `overlay=0:0:format=auto` in ffmpeg filter chain — without this, text disappears on video background.
7. **Multi-line karaoke (poems):** When user provides a poem/couplet text, use `references/multi-line-karaoke.md` pattern. Split into 2-line scenes, position text higher, add silence at end.
8. **Cross-fade transitions:** When combining Pexels + FLUX images, use `references/cross-fade-transitions.md` for smooth mid-scene blends.
9. **Sentence-boundary timing:** For precise karaoke sync, use `references/sentence-boundary-timing.md` — two Communicate instances for save + stream.

## Workflow

### 1. Write Script
~100 words for 30-40 second video. Split into sentences for subtitle timing.

### 2. Generate Voiceover
Use the `text_to_speech` tool OR the `edge-tts` Python package directly for voice selection:

```python
# Option A: default voice (auto-detect language)
text_to_speech(text=script, output_path="vox-voiceover.mp3")
ffmpeg -i vox-voiceover.ogg vox-voiceover.mp3  # convert OGG→MP3

# Option B: specific Vietnamese voice (Nam Minh - male)
import edge_tts, asyncio
text = "..."
async def gen():
    communicate = edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')
    await communicate.save('audio.mp3')
asyncio.run(gen())
```

Available Vietnamese voices: `vi-VN-NamMinhNeural` (male), `vi-VN-HoaiMyNeural` (female).

Check duration: `ffprobe -i audio.mp3` → compute `TOTAL_FRAMES = int(duration_sec * FPS)`. Different voices speak at different paces (Nam Minh is ~46s vs default ~54s for same text).

### 3a. Download Pexels Background Images
Use API key to search portrait-oriented images matching script topics:
```python
headers = {"Authorization": PEXELS_KEY}
requests.get(f"https://api.pexels.com/v1/search?query={query}&per_page=1&orientation=portrait", headers=headers)
```
Download images with `requests.get(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.pexels.com/"})`
Resize to render resolution (540x960 for speed, then upscale).

### 3b. Download Pexels Background Videos (for motion backgrounds)
For TikTok-style videos with moving backgrounds, use Pexels video API:
```bash
PEXELS_KEY='...'
curl -s "https://api.pexels.com/videos/search?query=fashion+dress&per_page=3&orientation=portrait&size=medium" \
  -H "Authorization: $PEXELS_KEY" | python3 -c "
import json,sys
data=json.load(sys.stdin)
for v in data.get('videos',[]):
    files = v.get('video_files',[])
    hd = [f for f in files if f.get('quality')=='hd' and f.get('width') in (540,720)]
    f = hd[0] if hd else files[0]
    print(f['link'], f['width'], f['height'], v.get('duration'))
" | while read url w h dur; do
    curl -sL -o "bg_video_$(basename $url)" "$url"
done
```
Select portrait orientation (720x1280 or 540x960) for TikTok/Shorts format. Check video duration with `ffprobe` — concatenate multiple clips with ffmpeg if needed to fill the target length.

### Paper Cutout Collage Style (no photos)

For the classic Vox paper-cutout look (no Pexels images needed):

1. Load `references/paper-cutout-style.md` for the full function library
2. Use `paper_texture((W,H))` as the background instead of Pexels images
3. Title text goes on colored paper swatches (rough edges)
4. Subtitles appear on white paper strips with colored outlines
5. Add `rough_circle()` decorative elements and `annotation_arrow()` pointers
6. Progress bar matches the scene's accent color
7. No bg_idx needed — scenes pick colors from the palette array

Key functions: `paper_texture()`, `rough_rect()`, `rough_circle()`, `annotation_arrow()`.

Palette: cream bg (245,240,230) + red/teal/yellow/navy/green/orange swatches.

See `references/paper-cutout-style.md` for the complete function reference.

### Cairo Vector Engine (3x faster than Pillow)

For animations that need smooth motion, transforms, or gradients, use `cairocffi` (already installed via `cairosvg` dependency):

```python
import cairocffi as cairo

W, H = 540, 960
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surface)

# Background
ctx.set_source_rgb(0.96, 0.94, 0.90)  # cream paper
ctx.paint()

# Animated circle
ctx.save()
ctx.translate(W/2, H/3)
ctx.arc(0, 0, radius, 0, 2*math.pi)
ctx.set_source_rgb(0.78, 0.27, 0.20)
ctx.fill()
ctx.restore()

# Text
ctx.set_font_size(40)
ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
x_bearing, y_bearing, w, h, x_adv, y_adv = ctx.text_extents(text)
ctx.move_to(W/2 - w/2, H/2 + h/2)
ctx.show_text(text)

# Save frame
surface.write_to_png(f"frame_{fn:05d}.png")
surface.finish()
```

**Performance:** ~18 fps on Samsung A245F vs ~6 fps for Pillow — 3x faster.

For the standard Vox kinetic-typography look with real photos:

**Resolution:** 540x960 (half), upscale to 1080x1920 in ffmpeg.

**Key components per frame:**
- **Background:** Pre-darkened Pexels image (gradient overlay: alpha 60-160 top to bottom)
- **Particles:** 15-25 gold dots floating via sin/cos
- **Gold accent line:** Animated center line (easeOutCubic)
- **Scene title:** Top center, animated in
- **Sentence subtitle:** Bottom bar, current sentence only, fades in/out. Previous sentence disappears.
- **Progress bar:** Bottom edge

**Sentence timing format (each sentence specifies its own background image):**
```python
sentences = [
    (start_sec, end_sec, "Sentence text", "SCENE TITLE", "🐷", bg_idx),
]
```
- `bg_idx` must match an index in the pre-loaded background images list (sorted alphabetically by filename)
- Download one Pexels image per scene topic, assign each scene the correct bg_idx
- Background images are sorted alphabetically — align bg_idx by listing files: `sorted(os.listdir(BG_DIR))`

**Auto-wrap subtitle text** (render loop):
```python
max_chars = 28  # at 540px width with font size 30
lines = []
for line in text.split('\n'):
    while len(line) > max_chars:
        at = line.rfind(' ', 0, max_chars)
        if at < 0: at = max_chars
        lines.append(line[:at].strip())
        line = line[at:].strip()
    if line: lines.append(line)
if len(lines) > 3: lines = lines[:3]; lines[-1] = lines[-1][:-3] + '...'
```

**Pre-load fonts once** outside render loop to avoid 1170x font load:
```python
TF = ImageFont.truetype(FONT, 45)  # title
SF = ImageFont.truetype(FONT, 32)  # subtitle
```

### 5a. Stitch with ffmpeg (static frames)
```bash
ffmpeg -framerate 30 -i frame_%05d.png -i audio.mp3 \
  -c:v libx264 -crf 20 -preset fast -vf scale=1080:1920 \
  -c:a aac -shortest -pix_fmt yuv420p output.mp4
```

### 5b. Composite: Motion Video + Cairo Text Overlay + Audio
For TikTok/Shorts with moving background + transparent text overlay:

**Step 1: Render Cairo overlay frames with transparent background**
Skip the background paint — only draw text, bars, and graphic elements. Cairo FORMAT_ARGB32 preserves alpha when written to PNG:
```python
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surface)
# DON'T ctx.paint() for background — leave transparent
# Draw only text, accent bars, price tag, etc.
# For bottom text readability, add semi-transparent dark overlay:
for i in range(250):
    a = (i/250) * 0.5
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.rectangle(0, H-250+i, W, 1)
    ctx.fill()
```

**Step 2: FFmpeg overlay** (inputs: video first, then overlay frames, then audio):
```bash
ffmpeg -y \
  -i background_video.mp4 \
  -framerate 30 -i overlay_frames/overlay_%05d.png \
  -i audio.mp3 \
  -filter_complex "[0:v]trim=0:20,setpts=PTS-STARTPTS,scale=540:960:flags=lanczos,fps=30[vbg]; \
                    [1:v][vbg]overlay=0:0,scale=1080:1920:flags=lanczos[out]" \
  -map "[out]" -map 2:a \
  -c:v libx264 -crf 22 -preset ultrafast -c:a aac -shortest -pix_fmt yuv420p \
  output.mp4
```
Note the option ORDER: all `-i` inputs come before `-filter_complex`, `-map` references output from filter chain `[out]` and audio input `2:a` (third input = index 2).

### 6. Cleanup
Remove frame directory and temp backgrounds.

### Composite: Cut-Out Photos on Paper

See `references/bg-removal.md` for the full function. Basic usage:

```python
from references.bg_removal import remove_background

# Pre-compute cutouts (once, before render loop)
cutout, mask = remove_background("photo.jpg")
cutout = cutout.resize((350, 350), Image.LANCZOS)

# In render loop: paste onto paper background with offset for collage feel
img = paper_bg.copy()
ox, oy = random.randint(-10, 10), random.randint(-10, 10)
img.paste(cutout, (W - 220 + ox, H//2 - 80 + oy), cutout)
```

**Pitfalls:**
- Pre-compute ALL cutouts before the render loop (not per frame)
- Composite adds ~5ms per paste — negligible for 1-2 cutouts per frame
- Bad cutouts (busy bg, subject touching edges) fall back to the previous circular-mask approach
- Verify cutout quality on first render; increase/decrease `threshold` (15-40) per image set

### Gemini SVG Paper Cutout (free, quota-limited)

Alternative: generate paper-cutout SVGs via Gemini API and render with cairosvg.

```bash
pip install cairosvg
```

```python
# Ask Gemini for a paper-cutout SVG for each scene
r = requests.post(f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={API_KEY}", json={
    "contents": [{"parts": [{"text": f"Create SVG paper cutout collage of: {prompt}. 540x960. Return ONLY valid SVG."}]}],
    "generationConfig": {"temperature": 0.8, "maxOutputTokens": 2000}
}, timeout=30)
svg = r.json()['candidates'][0]['content']['parts'][0]['text']

# Extract and render the SVG
import cairosvg, io
svg = svg[svg.index('<svg'):svg.index('</svg>')+6] if '<svg' in svg else None
if svg:
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=W, output_height=H, background_color="#f5f0e6")
    img = Image.open(io.BytesIO(png)).convert("RGB")
```

**Limitations:** Gemini free tier: 20 requests/min. Best for generating 1 SVG per scene. Falls back to procedural paper cutout on quota exhaustion.

### Gemini 2.5 Flash Image API (free, 500 images/day)

Direct image generation via Google's Nano Banana model — no SVG intermediate.

```python
API_KEY = "AIzaSyDWfcBQt3vflhb1BvjDGsCtYPVmr8HDW2I"

r = requests.post(
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent",
    headers={"x-goog-api-key": API_KEY},
    json={
        "contents": [{"parts": [{"text": "paper cutout style, geometric shapes, red and blue on cream"}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]}
    }, timeout=30)
```

Model IDs: `gemini-2.5-flash-image`, `gemini-3.1-flash-image-preview`, `gemini-3.1-flash-lite-image`.

**Key gotchas:**
- Endpoint: `v1beta/` NOT `v1/` (imagen-3.0-generate-001 endpoint is dead since Aug 2026)
- Header: use `x-goog-api-key` header NOT `?key=` URL param (latter can return 404 for image endpoints)
- Quota: 500 images/day free tier. 429 = wait for tomorrow or use SVG approach

## Cairo Vector Engine

For animations needing smooth motion, transforms, or gradients, use `cairocffi` (already installed as a `cairosvg` dependency). Cairo renders vector graphics with anti-aliasing — no pixelation, no jagged edges.

### Setup
```python
import cairocffi as cairo
W, H = 540, 960
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surface)
# ... draw commands ...
surface.write_to_png(f"frame_{fn:05d}.png")
surface.finish()
```

### Key Cairo Patterns for VOX

| Pattern | Code |
|---------|------|
| **Paper background** | `ctx.set_source_rgb(0.96, 0.94, 0.90)` then `ctx.paint()` |
| **Accent circle** | `ctx.arc(cx, cy, r, 0, 2*math.pi)` then `ctx.fill()` |
| **Rough-edged rect** | Use `draw_roughened_rect(ctx, x, y, w, h, seed)` with random offsets per vertex |
| **Text** | `ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)` then `ctx.show_text(text)` |
| **Cairo → ffmpeg** | Same as Pillow: save PNGs, stitch with ffmpeg |
| **Composite PNG** | `surface = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, w, h)` from PIL RGBA bytearray |

### Performance (real-world, production frames)
- **Cairo:** ~10 fps on Samsung A245F (Samsung galaxy phone, ARM64)
- **Pillow:** ~7 fps for same load — Cairo is ~50% faster
- 1101 frames: ~105s (Cairo) vs ~160s (Pillow)
- Short test sketches (~150 frames, no compositing) can hit ~18 fps
- Vector output is resolution-independent; upscale with ffmpeg `-vf scale=1080:1920`

### Cairo font sizes (used throughout this session's videos)
| Element | Pillow size | Cairo size | Font |
|---------|-------------|------------|------|
| Title | 45 | 36 | Bangers |
| Subtitle | 32 | 26 | Bangers |
| Number in circle | — | 28 | Bangers |

**Font preference:** Use Bangers (bold, large x-height) — PatrickHand was explicitly rejected as too small.

### Composition with PIL cutouts (chicken on paper)
```python
# Pre-load chicken cutouts as PIL RGBA → Cairo surface
from PIL import Image
pil_img = Image.open("cutout.png").convert("RGBA")
arr = bytearray(pil_img.tobytes())
surf = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, w, h)

# In render loop:
ctx.save()
ctx.translate(x_offset, y_offset)
ctx.rotate(slight_angle)  # for collage feel
ctx.set_source_surface(surf, 0, 0)
ctx.paint()
ctx.restore()
```

## Oval/Feathered Cutout (fallback when ML bg-removal not available)

When automatic background removal (edge detection + flood fill) loses parts of the subject, use a generous oval mask instead. This keeps 100% of the subject and creates a sticker-like appearance that fits the paper collage style.

```python
from PIL import Image, ImageDraw, ImageFilter

def oval_cutout(img_path, size=(350, 350)):
    """Oval mask — keeps all subject, smooth edges, sticker look"""
    img = Image.open(img_path).convert("RGB").resize(size, Image.LANCZOS)
    w, h = size
    margin = 15
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([margin, margin, w-margin, h-margin], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=8))
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    return rgba

# Pre-compute ALL cutouts once before render loop
cutout = oval_cutout("chicken_rooster.jpg")
cutout.save("cutout.png")
```

**When to use:** Direct subject extraction failed (too much of subject cut off). The oval blends into the paper texture naturally.

**When NOT to use:** Subject needs precise edge tracing (use `remove_background()` from `references/bg-removal.md`).

## Video Framework Comparison

When the user asks about dedicated video frameworks (not Pip installs but real engines), provide this comparison:

| Framework | Stars | Lang | Runs on Termux? | Best for |
|-----------|-------|------|-----------------|----------|
| **Manim** (3b1b/manim) | ⭐ 88.7k | Python | ❌ (pangocairo build fails on ARM64) | Math/explainer videos |
| **Remotion** (remotion-dev) | ⭐ 53.8k | React/TS | ❌ (needs Chrome) | Any production video |
| **Motion Canvas** | ⭐ 18.8k | TS | ❌ (needs browser) | Code-driven animations |
| **Revideo** (midrender/revideo) | ⭐ 3.9k | TS | ❌ (needs browser) | Remotion alternative |

Manim on Termux: requires `pangocairo >= 1.30.0` which depends on `xrender`/`xproto`/`kbproto` dev headers unavailable on Termux. Even with manual .pc files, `manimpango` can't build from source (no pre-built wheel for aarch64-linux-android).

## 👤 User Preferences (Vietnamese User — Quan Vũ @tigervu)

These are NOT pitfalls — they are the user's explicit style and quality standards embedded from past corrections. Always honor these before starting a new video project.

- **Paper cutout: NO scattered decorative shapes.** The user explicitly called random circles/strips "nhảy loạn xạ gây khó chịu" (chaotic, annoying). Clean = ONE focal circle + title strip + subtitle strip + progress bar. Do NOT add decorative blobs, torn-paper edges scattered around, or random colored circles.  
- **Font: use Bangers (bold) or NotoSans for readability.** PatrickHand was rejected as too small. Pre-download fonts:  
  ```bash
  curl -sL "https://github.com/google/fonts/raw/main/ofl/bangers/Bangers-Regular.ttf" -o Bangers.ttf
  curl -sL "https://github.com/google/fonts/raw/main/ofl/notosans/NotoSans%5Bwdth%2Cwght%5D.ttf" -o NotoSans.ttf
  ```
  Install under `/data/data/com.termux/files/usr/share/fonts/TTF/`. Bangers is preferred for titles (large, bold), NotoSans for subtitles (clean, modern).  
- **Color accuracy matters.** User noticed when R/B was swapped (red comb appeared purple). Always verify frame 1 after changing Cairo byte order, and re-check when transitioning between Pillow and Cairo backends.
- **Sentence-level subtitles, not word-level.** Previous sentence must disappear completely before next appears. No text accumulation. Auto-wrap at 28 chars/line (540px render width). Max 3 lines.
- **Vietnamese TTS: Nam Minh (male) voice preferred.** Use `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')`. Hoai My (female) is backup. Duration differs from default voice — always recalculate TOTAL_FRAMES after changing voice.
- **Cost-sensitive:** Always prefer yt-dlp + edge-tts + ffmpeg + Cairo (free) → Gemini Image API (free 500/day) → procedural Paper cutout (free). NEVER use paid APIs without asking first. ⚠️ Google FLow (labs.google/fx) hiện là subscription service, không còn free.
- **No price on affiliate videos.** User explicitly said \"Không để giá vì họ giảm nhiều theo thời điểm\" (prices change too frequently). Use \"LINK Ở BIO\" as CTA button instead of a price tag. Apply to ALL TikTok affiliate product videos.
- **Brief, direct, fast execution.** User corrected slowness (\"Rõ ràng mày biết mà lười\"). Don't explain, don't plan aloud — just execute. Progress updates as minimal status lines. Tables and bullet lists over prose.
- **🔴 FULL VIETNAMESE DIACRITICS MANDATORY (🚨 TOP FAILURE POINT).** This is the #1 reason the user corrects you — they did so TWICE in a single session. ALL Vietnamese script text MUST include full diacritics (ă, â, đ, ê, ô, ơ, ư). Writing non-diacritic shorthand (\"Ban dang tim\" instead of \"Bạn đang tìm\") causes: (a) Edge TTS loses Vietnamese intonation, producing a flat/robotic voice — user will say \"giọng không phải Nam Minh\"; (b) user will say \"tiếng Việt không dấu\" with visible frustration. Write the script array with proper diacritics FROM THE START — never write a placeholder and plan to \"fix it later\". Verify first frame text renders with correct diacritics (using font that supports them — DejaVu Sans and Bangers both work).
- **Karaoke subtitles:** User explicitly asked for word-by-word highlighting synced to audio — "chỉnh dòng chữ phụ đề khớp với giọng đọc giống như karaoke". Apply the karaoke algorithm (equal-time partition per word, current word in orange #e08c1a, past dimmed, future normal) to ALL new videos. Plain subtitle block is deprecated.
- **🔴 KHÔNG làm slideshow!** User đã sửa: "Giống slide show chưa đạt video". Video cần: kinetic typography (từng dòng xuất hiện động với zoom-in + slide-up, staggered timing mỗi dòng cách nhau 0.1-0.15s), particle nền floating (gold dots 30-40 hạt), gradient glow chuyển động, animated charts (line tự vẽ, điểm pop-in), scene transition cross-fade (không cut cứng), MC host ở góc. Tránh: fade in/out toàn bộ paragraph, static text, slideshow feel. Mỗi scene = tối thiểu 3-4 yếu tố chuyển động đồng thời.
- **MC Host overlay:** User yêu cầu thêm hình MC (người dẫn chương trình) ở góc video. Pattern: FLUX gen ảnh MC (female cho giọng nữ, male cho giọng nam) → PIL oval cutout → Cairo surface → overlay góc dưới với glow phía sau. Chuyển vị trí MC theo từng scene (bottom-right → bottom-left → top-right → top-left) để đỡ nhàm. MC floating animation (sin wave bob ±5px). Name tag "YOUR HOST" bên dưới.
- **16:9 landscape cho US market:** Khi làm video cho thị trường Mỹ, dùng 16:9 (1280x720 → upscale 1920x1080) thay vì 9:16 portrait. Bố trí text trái, visual phải. Giọng en-US-JennyNeural (female, warm) cho US finance education. Không dùng `text_to_speech` tool — dùng `edge-tts --voice en-US-JennyNeural --file script.txt --write-media audio.mp3`.
- **VPS render faster than phone:** LowendViet VPS (2GB/1-core) render Cairo ~15fps vs Termux phone ~7-10fps. Chênh lệch ~2x. Pipeline: scp script + assets → SSH → render → scp output back. Xem `references/vps-render-technique.md`.
- **Vietnamese accent:** Use `vi-VN-NamMinhNeural` for male narration. The English default voice sounds wrong for Vietnamese text.



## Fly-In/Fly-Out Animation (Cairo or Pillow)

Images slide in from right at scene start, slide out left at scene end. **CRITICAL: use smooth sway factor to prevent jitter at transition boundaries** — without it the image jumps 8px between fly-in and resting phase, producing visible stutter.

```python
# In render loop, for each scene:
target_x, target_y = W - 400, H//2 - 200  # resting position
sway_factor = 0  # smooth transition of sway motion — prevents jitter
if sp < 0.25: sway_factor = (sp / 0.25)**2        # build up from 0
elif sp > 0.85: sway_factor = ((1-sp) / 0.15)**2   # fade out to 0
else: sway_factor = 1

sway_x = int(sway_factor * 8 * sin(sec*0.5+bi))   # only sways when fully visible
sway_y = int(sway_factor * 8 * cos(sec*0.3+bi))

# Fly-in phase (sp 0→0.25): enter from right, INCLUDING sway_x in position
if sp < 0.25:
    fly_t = 1 - (1-(sp/0.25))**3  # ease-out
    ix = target_x + int((1-fly_t) * 200) + sway_x  # sway_x included = no jump
    iy = target_y + sway_y
# Fly-out phase (sp 0.85→1.0): exit left, sway fades
elif sp > 0.85:
    fly_t = ((sp-0.85)/0.15)**2  # ease-in
    ix = target_x - int(fly_t * 500) + sway_x
    iy = target_y + sway_y * (1-fly_t*0.5)
# Resting phase: gentle sway with full opacity
else:
    ix = target_x + sway_x; iy = target_y + sway_y
```
# Fade during transitions
fade_alpha = min(1, sp/0.12) if sp < 0.25 else (1 if sp < 0.85 else max(0, (1-sp)/0.12))
```

## Sentency Boundary TTS Sync (Edge TTS SentenceBoundary events)

Edge TTS does NOT provide word-level timestamps (no `WordBoundary` events — only `audio` and `SentenceBoundary` exist). To sync subtitles more accurately than equal-time per scene:

1. **Use `SentenceBoundary` events** for exact sentence offset + duration:
   ```python
   # Must use TWO separate Communicate instances (save() and stream() each consume the stream once)
   await edge_tts.Communicate(text, 'vi-VN-NamMinhNeural').save(AUDIO)
   
   sentences = []
   c = edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')
   async for event in c.stream():
       if event['type'] == 'SentenceBoundary':
           sentences.append({
               'offset': event['offset'],      # microseconds from start
               'duration': event['duration'],   # microseconds
               'text': event['text']
           })
   ```
2. **Divide equally per word** within each sentence boundary:
   ```python
   for si, (sent_text, title) in enumerate(script):
       sb = sentences[si]
       sent_start = sb['offset'] / 10000000    # μs → seconds
       sent_dur = sb['duration'] / 10000000
       words = sent_text.split()
       per_word = sent_dur / len(words)
       for wi, w in enumerate(words):
           ws = sent_start + wi * per_word
           we = ws + per_word
   ```
3. **CRITICAL: Two Communicate instances.** `stream()` can only be called once per instance. Use first instance for `.save()` to file, second fresh instance for `.stream()` to get boundaries. Using the same instance for both raises `RuntimeError: stream can only be called once.`

## Multi-Line Karaoke (Poem / Couplet Style)

For videos where each scene contains 2+ lines of text (poetry, song lyrics, couplets), use multi-line karaoke. This differs from sentence-level karaoke — both lines are visible simultaneously, with word highlighting tracking across lines.

**Scene format (pre-split couplets):**
```python
couplets = [
    (0, 5, "Lịch sử nước Việt ngàn đời,\nBác Hồ viết gọn sáng ngời non sông.", "TITLE"),
    (5, 10, "Mỗi câu đọng một tấm lòng,\nGiúp con cháu hiểu cha ông thuở nào.", "TITLE 2"),
]
```

**Render loop pattern:**
```python
# Split into lines
lines = couplet.split('\n')  # 2 lines

# Get all words across both lines for karaoke timing
all_words = [w for line in lines for w in line.split()]
wdur = max((se-ss)/max(len(all_words), 1), 0.01)
wi = max(0, min(int((sec-ss)/wdur), len(all_words)-1))

# Find which line the current word belongs to
word_idx = 0; cur_line = 0
for li, line in enumerate(lines):
    lw_count = len(line.split())
    if word_idx + lw_count > wi:
        cur_line = li
        break
    word_idx += lw_count
local_wi = wi - sum(len(l.split()) for l in lines[:cur_line]) if cur_line > 0 else wi
line_words = lines[cur_line].split()

# Render each line
for li, line in enumerate(lines):
    words = line.split()
    ypos = by + li * 42
    total_w = sum(ctx.text_extents(w)[4] + 8 for w in words) - 8
    cx = W2 - total_w/2
    for wi2, w in enumerate(words):
        is_cur = (li == cur_line and wi2 == local_wi)
        # Highlight current word in gold/orange, others in white
        ctx.set_source_rgba(1, 0.7, 0.1, alpha) if is_cur else ctx.set_source_rgba(1, 1, 1, alpha)
        ctx.move_to(cx, ypos)
        ctx.show_text(w)
        cx += ctx.text_extents(w)[4] + 8
```

**When to use:** The user sends a poem or lyrical text. Each scene = 2 lines (1 couplet). Position text higher on screen to fit both lines. Use a slower pace (~2.5s per line pair) vs standard sentence timing (~4s). Add 2-3s silence at the end for emotional landing.

## Cross-Fade Image Transitions (Mid-Scene)

For videos with two background images per scene (e.g. Pexels real photo + FLUX generated image), use cross-fade transitions at the midpoint:

```python
# Each scene has img1_path and img2_path
# sp = scene progress (0→1)

# Scene phases:
# sp 0.00-0.25: img1 visible, zooming gently
# sp 0.25-0.50: cross-fade from img1 → img2
# sp 0.50-1.00: img2 visible, zooming gently

# Phase 1: First image (start → mid)
if sp < 0.25:
    z1 = 1.0 + 0.02*math.sin(sec*0.3)
    ctx.set_source_surface(bg_cache[img1_path], 0, 0)
    ctx.paint()

# Phase 2: Cross-fade (mid-point)
if 0.25 <= sp < 0.50:
    alpha = (sp-0.25)/0.25  # 0→1
    z1 = 1.0 + 0.02*math.sin(sec*0.3)
    ctx.save(); ctx.translate(W/2,H/2); ctx.scale(z1,z1); ctx.translate(-W/2,-H/2)
    ctx.set_source_surface(bg_cache[img1_path], 0, 0); ctx.paint(); ctx.restore()
    ctx.save(); ctx.translate(W/2,H/2); ctx.scale(z2,z2); ctx.translate(-W/2,-H/2)
    ctx.set_source_surface(bg_cache[img2_path], 0, 0); ctx.paint_with_alpha(alpha); ctx.restore()

# Phase 3: Second image (mid → end)
if sp >= 0.50:
    z2 = 1.0 + 0.02*math.sin(sec*0.3+1)
    ctx.set_source_surface(bg_cache[img2_path], 0, 0)
    ctx.paint()
```

Each image gets its own gentle zoom factor (different `sin` phase) so both appear to breathe independently during the cross-fade — more natural than a hard cut.

**Used when:** User asks to combine "ảnh thật" (real photos) with "ảnh FLUX" (AI-gen) for historical/cultural videos. Pexels provides authentic context; FLUX provides specific historical subjects not available in stock photography.

## Karaoke Subtitle (Word-by-Word Highlight) — NEW July 2026

**User request:** "chỉnh dòng chữ phụ đề khớp với giọng đọc giống như karaoke" — sync word highlighting with audio.

Edge TTS does not export word-boundary timestamps in its streaming API. **Workaround: equal-time partition** of each scene's duration across its words.

Algorithm (replaces the plain `for li,l in enumerate(lines): ctx.show_text(l)` block):

```python
kwords = txt.split()
wdur = (se - ss) / len(kwords)
wi = int((sec - ss) / wdur)
if wi >= len(kwords): wi = len(kwords) - 1

# Auto-wrap into lines (max 28 chars)
lines = []; cur = []
for w in kwords:
    test = ' '.join(cur + [w])
    if len(test) > 28 and cur:
        lines.append(cur); cur = [w]
    else: cur.append(w)
if cur: lines.append(cur)
if len(lines) > 3: lines = lines[:3]; lines[-1][-1] = '...'

# Find which line contains the current word
word_idx = 0; cur_line = 0
for li, lw in enumerate(lines):
    if word_idx + len(lw) > wi: cur_line = li; break
    word_idx += len(lw)
local_wi = wi - sum(len(l) for l in lines[:cur_line])

for li, line_words in enumerate(lines):
    ypos = by + 22 + li * 38 + 14 + slide
    # Calculate total line width
    total_w = sum(ctx.text_extents(w)[4] + 8 for w in line_words) - 8
    cx = W/2 - total_w/2  # centered
    for wi2, w in enumerate(line_words):
        is_cur = (li == cur_line and wi2 == local_wi)
        ctx.set_source_rgba(*(0.88,0.55,0.10,alpha) if is_cur else (0.16,0.14,0.12,alpha))
        ctx.move_to(cx, ypos); ctx.show_text(w)
        cx += ctx.text_extents(w)[4] + 8
```

**Limitations:**
- Word timing is approximate (equal partition), not phoneme-accurate. Error <0.2s per word — fine for VOX collage style.
- Vietnamese compound words split correctly since Edge TTS speaks each syllable distinctly.

**To toggle:** Keep both karaoke and plain blocks in the script; comment one out.

## Text Effects (Cairo)

**Title zoom:** Scale from 0.5 → 1.0 during first 20% of scene:
```python
if sp < 0.2: zoom = 0.5 + 0.5 * (sp / 0.2)
else: zoom = 1
ctx.save()
ctx.translate(W//2, title_y)
ctx.scale(zoom, zoom)
# ... draw text centered at (0,0) ...
ctx.restore()
```

**Subtitle slide-up:** Text slides up from 20px below during first 30%:
```python
slide_off = int((1-sp) * 20) if sp < 0.3 else 0
ctx.move_to(x, y + slide_off)
```

## Playwright Setup (Ubuntu VPS)

For TikTok URL extraction (product images, video thumbnails) that requires a real browser:

```bash
source /root/voxenv/bin/activate
pip install playwright
python3 -m playwright install chromium
apt install -y libatk-bridge2.0-0 libgtk-3-0 libx11-xcb1 libxcb-dri3-0 libdrm2 libgbm1 libasound2 libxkbcommon0 libxshmfence1
```

**TikTok oEmbed (no CAPTCHA, returns thumbnail + author):**
```python
import requests
r = requests.get(f'https://www.tiktok.com/oembed?url={url}', headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})
data = r.json()
# data['thumbnail_url']  # HD thumbnail
# data['author_name']     # Shop name
```

**TikTok product URL og_info parsing (avoids CAPTCHA):**
When the user sends a `vt.tiktok.com/ZS...` product link, navigate with Playwright using `wait_until='commit'` to grab the HTML before CAPTCHA loads. The redirect URL contains `og_info` JSON with product title + image URL:
```python
import re
html = await page.content()
match = re.search(r'og_info=([^&]+)', html)
import urllib.parse
og_info = json.loads(urllib.parse.unquote(match.group(1)))
# og_info['title']  # Product name
# og_info['image']  # 260x260 thumbnail URL
```
Then download full-size by replacing resize params:
```python
full_url = og_image.replace('resize-webp:260:260.webp', 'origin-jpeg.jpeg').split('?')[0]
```

## VPS Setup for VOX Rendering (LowendViet / budget VPS)

When deploying the VOX pipeline on a budget VPS (2GB RAM, 20GB SSD, single core):

### OS & Dependencies
```bash
# Ubuntu 22.04 minimal
apt install -y ffmpeg python3.10-venv python3-pip
python3 -m venv /root/voxenv
source /root/voxenv/bin/activate
pip install edge-tts pillow cairocffi requests
```

### Common Pitfalls on Vietnamese VPS
- **apt IPv6 timeout:** Vietnamese VPS often lack IPv6. Force IPv4: `echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4`
- **Slow US mirrors:** Replace with Vietnamese mirror: `sed -i 's|http://us.archive.ubuntu.com/ubuntu|http://mirrors.xtom.com/ubuntu|g' /etc/apt/sources.list`
- **Expired root password:** Some budget VPS ship with expired passwords. Use expect to reset:
  ```
  spawn sshpass -p "OldPass" ssh -p PORT root@IP
  expect "Current password:" { send "OldPass\r" }
  expect "New password:" { send "NewPass\r" }
  expect "Retype new password:" { send "NewPass\r" }
  ```
- **SSH on non-standard port:** LowendViet uses port 22601 by default.
- **sshpass for automation:** Install `pkg install -y sshpass` (Termux) or `apt install sshpass` (Linux).

### Performance on 2GB / 1-core (LowendViet VPS)
- 1624 frames (54s @ 30fps): **~2 min** Cairo render (VPS x86_64, 1 core) vs **~4-5 min** (Termux ARM64)
- 600 frames (20s @ 30fps): ~5s Cairo render, ~3s ffmpeg stitch. Total ~10s.
- 3000 frames (100s): ~2.5 min Cairo render, ~30s ffmpeg. Total ~3 min.
- **RAM usage:** Python + Cairo ~25-50MB. Leaves ~1.5GB free for OS.
- Render at 540x960 (phone) or 1280x720 (VPS), upscale to 1080x1920/1920x1080 in ffmpeg with `-preset ultrafast -crf 23` (VPS 1 core) or `-preset fast -crf 18` (phone, more cores).
- **VPS faster than phone ~2x** due to x86_64 CPU vs ARM64.
- **ffmpeg overlay alpha discarding:** When compositing transparent Cairo overlay frames on video backgrounds, ffmpeg strips the PNG alpha channel unless explicitly told to preserve it. **Fix:** add `format=rgba` filter before overlay and use `overlay=0:0:format=auto`:
  ```bash
  [1:v]format=rgba[over];[vbg][over]overlay=0:0:format=auto
  ```
  Without this, text and graphic elements become invisible on the motion background.

## Background Music (free, no copyright)

Generate ambient background music with ffmpeg built-in filters:
```bash
ffmpeg -f lavfi -i "anoisesrc=d=52:c=pink:a=0.5" \
  -af "volume=0.3,lowpass=f=800,highpass=f=100" bg-music.mp3
```

Mix with voiceover during final ffmpeg stitch:
```bash
ffmpeg ... -i voiceover.mp3 -i bg-music.mp3 \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:weights=1 0.15[audio]" \
  -map 0:v -map "[audio]" ... output.mp4
```
- `weights=1 0.15`: voiceover at 100%, bg music at 15% volume
- Adjust ambient duration to match audio:
  - Get audio duration: `ffprobe -i audio.mp3 -show_entries format=duration -v quiet -of csv=p=0`
  - Set `d=SECONDS` in the anoisesrc filter

## Reusing Resources Across Videos (Finance Pattern — Discovered July 2026)

This session's 4 finance videos (8-khoản-đầu-tư, thu-nhập-thụ-động, 10-nghề-tay-trái, 45-day-credit-card) proved a reuse pattern that cuts new-video time from ~20 min to ~5 min.

**Resource hierarchy (download once, reuse forever):**
1. **`finance_oval/`** — savings, rental, stocks, AI, books, insurance, domain, coffee, health, passive-income, financial-freedom, budget-planning (12 images)
2. **`paper_bg/`** — paper textures (beige, kraft, scrapbook, vintage) — 8 images
3. **`bg-music.mp3`** — ambient pink noise generated once with ffmpeg

**To create a new finance video:**
1. Write new script + scenes array (12 lines max)
2. Generate Nam Minh TTS: `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')`
3. Copy an existing render script → replace `scenes`, `AUDIO`, `OUTPUT`
4. Run render

**Example from this session:** After the first finance video, videos 2-4 each took only the TTS generation time (~30s) + render time (~3min) — no new downloads, no new cutouts.

## TTS Priority (Nam Minh — MUST use direct edge-tts, NOT text_to_speech tool)

The `text_to_speech` Hermes tool does NOT guarantee Vietnamese voice selection. For Nam Minh: use edge-tts Python directly.

✅ **DO this:**
```python
import edge_tts, asyncio
async def gen():
    await edge_tts.Communicate(text, 'vi-VN-NamMinhNeural').save('audio.mp3')
asyncio.run(gen())
```

❌ **DON'T rely on `text_to_speech` tool** — it may use the default English voice, which sounds wrong for Vietnamese text.

Nam Minh speaks faster than the default voice: ~46s vs ~54s for 130 words. Always recalculate TOTAL_FRAMES after changing voice.

## Finance-Video Clone Pipeline (Vietnamese YouTube → VOX Short)

Trigger: user sends a Vietnamese finance YouTube URL and says "làm video vox" (make a VOX video of it). This workflow re-uses the standard VOX pipeline with a finance-specific template.

### Script Pattern (condense 20–25 min → 60s)

See `references/narrative-arcs.md` for the full narrative arc library. The finance clone pattern:

- **Hook** (0–5s): Posing question from original video
- **Story** (5–10s): Concrete character/example (e.g. "Nam, kỹ sư IT lương 40 triệu...")
- **Math** (10–25s): Key numbers from original (e.g. "cần 2,4 tỷ để có 10 triệu/tháng")
- **Message** (25–45s): The core insight ("thu nhập thụ động là phần thưởng cuối cùng")
- **Call to action** (45–60s): Motivational close

### Reusable Resources (download once, reuse across finance videos)
- `finance_oval/` (12 images: savings, rental, stocks, AI, books, insurance, domain, coffee, health, passive-income, financial-freedom, budget-planning)
- `paper_bg/` (4 paper textures)
- `bg-music.mp3` (ambient pink noise)
- These are shared across all finance videos. After the first video, new finance videos only need: new script → new TTS → new scenes array → run render.

### Scene Structure Template
```python
scenes = [
    (0, 5, "Hook question...", "TITLE", 0),
    (5, 9, "Story intro...", "STORY", 1),
    (9, 14, "The math/reality...", "MATH", 2),
    (14, 19, "Why it doesn't work...", "WHY", 3),
    # ... continue to scene 10-12
    (49, 55, "Call to action...", "FINAL", 5),
    (55, 60, "Motivational closing...", "CLOSE", 4),
]
```

## TikTok Affiliate Product Extraction (CAPTCHA Bypass)

When user sends a `vt.tiktok.com/ZS...` TikTok product link:

1. **oEmbed API** (no CAPTCHA, fastest):
   ```python
   r = requests.get(f"https://www.tiktok.com/oembed?url={url}")
   data = r.json()  # {thumbnail_url, author_name, title}
   ```

2. **og_info parse** (when you need the product image URL, not just thumbnail):
   Playwright navigate with `wait_until='commit'` — before CAPTCHA loads, the redirect URL already contains `og_info` JSON (product title + image). Extract: 
   ```python
   import re, urllib.parse, json
   html = await page.content()
   match = re.search(r'og_info=([^&]+)', page.url)
   og = json.loads(urllib.parse.unquote(match.group(1)))
   # og['image'] has URL like "...resize-webp:260:260.webp?..."
   # Replace with origin-jpeg for full resolution:
   full_url = og['image'].replace('resize-webp:260:260.webp', 'origin-jpeg.jpeg').split('?')[0]
   ```
3. **No price display** on affiliate videos — user explicitly said prices change too often. Use "LINK Ở BIO" instead.

## AI Video Generation: LTX vs Pixverse Routing (Known Limitation)

When using `video_generate` with `image_url` (image-to-video), the Hermes Gateway **silently routes to Pixverse V6** even when the configured model is `fal-ai/ltx-2.3-22b/text-to-video`. This happens because:

1. LTX 2.3 has a separate `image-to-video` endpoint (`fal-ai/ltx-2.3-22b/image-to-video`) but the gateway always chooses Pixverse for image-to-video modality.
2. Direct FAL API calls to Pixverse/LTX fail with `"User is locked. Reason: Exhausted balance"` because the FAL key has no direct credits — only the Nous gateway has credits.
3. **Result:** Image-to-video always goes through Pixverse V6 ~$0.025/5s. Accept this — the quality is good and the cost is marginal. Do NOT try to force LTX via direct API calls (they will fail with balance errors).

**Pricing comparison (through Nous gateway, July 2026):**
| Pipeline | Cost | Notes |
|----------|------|-------|
| Cairo only (static images) | $0 | Best for text-heavy |
| Pixverse V6 5s image-to-video | ~$0.025 | Auto-routed by gateway |
| FLUX image gen (per image) | ~$0.01-0.03 | Used as reference |

## 3-Reference AI Video Pipeline (FLUX + Pexels + Product Image)

For professional-looking TikTok affiliate videos, combine three image sources as references for Pixverse image-to-video:

1. **FLUX generated model image** — `image_generate` tool with prompt describing model + product
2. **Pexels background** — free stock image for context (living room, studio, etc.)
3. **TikTok product image** — extracted from product link (see CAPTCHA bypass above)

**Workflow:**
```python
# Step 1-3: Prepare 3 images (FLUX model, Pexels bg, TikTok product)
# Step 4: Upload to temp host (uguu.se)
curl -s -F "files[]=@model.png" https://uguu.se/upload
# Returns: {"success":true,"files":[{"url":"https://n.uguu.se/xxxx.jpg"}]}

# Step 5: Generate video with references via video_generate tool
video_generate(
    image_url="https://n.uguu.se/model.jpg",  # Main subject
    reference_image_urls=["pexels_bg_url", "tiktok_product_url"],
    prompt="Model holding product in beautiful setting",
    duration=5, resolution="720p"
)
```

**Cost:** ~$0.03 (FLUX) + $0.025 (Pixverse) = **~$0.055 total** per 5s clip.
Then loop in Cairo pipeline for full 20s video.

**Free image hosts that FAL can download from:** `uguu.se` (tested working), `tmpfiles.org` (works with direct URL). Avoid `file.io`, `0x0.st` (disabled FAL blocks these).

## Pitfalls (most-fixed first)

**🔴 #1: Vietnamese text without diacritics.** The user corrected this TWICE in one session. Every sentence in the script array MUST have full Vietnamese diacritics. Write with diacritics FROM THE START.

**🔴 #2: TTS crash when sentences end with `?` or `!`.** Edge TTS raises NoAudioReceived when given text with `?.` or `!.` sequences. This happens when joining sentences that end with `?`/`!` using join. Fix: ALWAYS join with plain space: `full_text = " 

- **🚨 Cairo `create_for_data` buffer mismatch on x86_64 VPS:** PIL `tobytes()` stride may not match Cairo's expected stride (4-byte aligned). On x86_64 VPS, RGB PIL → Cairo FORMAT_RGB24 fails with "Got N bytes buffer, needs at least M". **Fix:** use `create_from_png()` instead:
  ```python
  img = Image.open(path).convert("RGBA")
  tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
  img.save(tmp.name)
  surf = cairo.ImageSurface.create_from_png(tmp.name)
  os.unlink(tmp.name)
  ```
  This works on both ARM64 and x86_64. For performance-critical paths, pre-save static background images as PNGs once, then `create_from_png` per frame.

- **VPS ffmpeg multiple processes will starve single-core CPU:** If multiple ffmpeg encodes run simultaneously (from aborted previous runs), they compete for the same CPU core. Speed drops from ~16fps to ~2-3fps. **Fix:** always `pkill -9 ffmpeg` before starting a new encode on the VPS. **Best VPS ffmpeg:** use `setsid ffmpeg -y ... < /dev/null > /root/ffmpeg_log.txt 2>&1 &` to run truly detached. Don't upscale 1080p on 1-core VPS — keep 720p native with `-preset ultrafast -crf 28`.\n\n- **Copyright-safe content strategy:** User asked about cloning YouTube videos (keep video, replace audio). This is HIGH copyright risk. Safer approach: extract ideas + data from competitor video → write original script → use a few frames as visual reference (fair use) → add Cairo overlay + MC + own voiceover. Best format: **Reacting to Comments** (read viewer comments + give own take — 100% original commentary). See `references/reacting-to-comments-format.md`.\n\n- **USA niche RPM data (July 2026 research):** Finance $14-38, Make Money Online $15-20, Real Estate $10-16, Home Robotics $10-18, Self-Improvement $8-12, Science/Space $9-15, Geography $5-8. Highest view:sub ratio channels: Tech Call 220:1 (8.9K subs, 1.97M views), Wascemal 1,112:1 (69.8K subs, 77.6M views), Roots Investment 3,805:1 (2.6K subs, 10M views). Full research in `references/us-niche-research-2026.md`.
  sshpass -p 'PASS' ssh -p PORT user@IP "cd /project && source venv/bin/activate && python3 render.py"
  # Background process — check progress periodically:
  sshpass ... "ls frames/ | wc -l"
  # When TOTAL_FRAMES counted, run ffmpeg:
  sshpass ... "ffmpeg -y -framerate 30 -i frames/frame_%05d.png ..."
  ```
  Alternative: break render into batches and use `notify_on_complete=true` with background terminal.

- **🚨 FFMpeg overlay discards alpha on transparent PNG overlays:** When compositing Cairo transparent overlay frames over a video background, ffmpeg strips the PNG alpha channel unless explicitly told to preserve it. **Fix:** insert `format=rgba` before the overlay filter and use `overlay=0:0:format=auto`:
  ```bash
  [1:v]format=rgba[over];[vbg][over]overlay=0:0:format=auto,scale=1080:1920[out]
  ```
  Without this, all text and graphic elements become invisible — you get a video with no text overlay and no error message.
  **Full correct command order (inputs first, then filter_complex, then maps):**
  ```bash
  ffmpeg -y -i bg_video.mp4 -framerate 30 -i overlay_%05d.png -i audio.mp3 \
    -filter_complex "[0:v]trim=0:20,scale=540:960,fps=30[vbg];[1:v]format=rgba[over];[vbg][over]overlay=0:0:format=auto,scale=1080:1920[out]" \
    -map "[out]" -map 2:a ... output.mp4
  ```

- **TikTok product image: og_info URL gives only 260×260 thumbnail.** Use the `origin-jpeg` trick for full-res (up to 800×800):
  ```python
  og_url = "https://...~tplv-aphluv4xwc-resize-webp:260:260.webp?dr=15582&t=..."
  full_url = og_url.replace('resize-webp:260:260.webp', 'origin-jpeg.jpeg').split('?')[0]
  ```
  Download with `Referer: https://www.tiktok.com/` + `User-Agent: Mozilla/5.0` headers.
  For **video links** (no product info), use TikTok oEmbed API instead:
  ```python
  r = requests.get(f'https://www.tiktok.com/oembed?url=https://www.tiktok.com/@{user}/video/{id}')
  thumbnail_url = r.json()['thumbnail_url']  # HD thumbnail, no auth needed
  ```

- **Gemini Image API errors:** 429 = daily quota exhausted (500 free/day). 404 if model ID is wrong. Use `v1beta/` not `v1/` endpoint. Pass API key in `x-goog-api-key` header, not URL query param.
- **Gemini SVG endpoint same quota:** `gemini-2.5-flash` text (for SVG generation) shares rate limit with image endpoint. If SVG fails, check HTTP 429 first.
- **Pexels 403:** Add `Referer: https://www.pexels.com/` + `User-Agent: Mozilla/5.0` to download requests. Use `requests.get()` not `urllib.urlretrieve`.
- **Pexels bg_idx mapping:** Download one image per topic, list files via `sorted(os.listdir(BG_DIR))`, verify content with Gemini vision before mapping scenes. DO NOT guess by filename — a file named "farm_animals_kids.jpg" may contain goats not chickens. Index 0 = first file alphabetically.
- **Slow rendering:** Render at 540x960, upscale in ffmpeg. Pre-load fonts outside render loop. Pre-darken backgrounds once at load time. Paper-cutout is ~50% slower than photo style.
- **Paper runtime:** 1315 frames ≈ 600s on Samsung A245F. 1628+ frames → timeout risk. Pre-render or split into batches.
- **Cairo slower than expected on complex frames:** ~10fps on phone (still 50% faster than Pillow's ~7fps). Edge detection + flood fill is slow per-image but pre-computed once.
- **Font not found Termux:** `/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf`
- **Font not found VPS (Oracle Linux 7):** `/usr/share/doc/HTML/common/fonts/overpass_bold-web.ttf`
- **Subtitle overflow:** Sentence-level, not word-level. Auto-wrap at 28 chars/line. Max 3 lines. Previous sentence disappears fully before next appears.
- **Audio sync:** Recalculate `TOTAL_FRAMES = int(duration_sec * FPS)` after changing TTS voice. Nam Minh ≈ 46s for 130 words; default English ≈ 54s.
- **Edge TTS timeout on scripts >150 syllables:** `edge_tts.Communicate().save()` times out (~20-30s) on Termux for scripts with >~150 Vietnamese syllables. **Fix: dùng edge-tts CLI** (ổn định hơn Python API cho script dài). Chunk 700-800 chars (~150-170 từ):
  ```bash
  edge-tts --voice vi-VN-NamMinhNeural --file script_chunk.txt --write-media chunk.mp3
  ```
  CLI không bị timeout như Python API. Sau đó concat:
  ```bash
  for f in chunk_*.mp3; do echo "file '$PWD/$f'" >> list.txt; done
  ffmpeg -f concat -safe 0 -i list.txt -c copy full.mp3
  ```
  Nếu vẫn muốn dùng Python API, split tay:
  ```python
  parts = ["part1...", "part2...", "part3..."]
  async def gen():
      import edge_tts
      for i,part in enumerate(parts):
          await edge_tts.Communicate(part, 'vi-VN-NamMinhNeural').save(f'a{i}.mp3')
  asyncio.run(gen())
  # ffmpeg -i "concat:a0.mp3|a1.mp3|a2.mp3" -acodec copy audio.mp3
  ```
  The Hermes `text_to_speech` tool doesn't have this timeout but uses default voice (not Nam Minh).

- **🔴 #4: TTS text join — NEVER join with ". " when sentences end with ?/!. Edge TTS raises NoAudioReceived on ?. / !. sequences.** When joining scene sentences for TTS input, use " ".join(...) not ". ".join(...). If any sentence ends with ? or !, the . + sentence-terminal creates ?. / !. which edge-tts interprets as malformed characters, producing NoAudioReceived error. Fix (verified production): full_text = " ".join([t[2] for t in scenes]).
- **Paper-cutout output size:** 22MB vs 4MB for photo style (noise reduces compression efficiency).
- **Paper grain is CPU-heavy:** `Image.effect_noise` on every frame. Consider pre-computing static backgrounds or reducing grain opacity to 0.2.
- **Cairo ImageSurface.create_for_data buffer crash on x86_64:** When passing PIL `tobytes()` to `cairo.ImageSurface.create_for_data()`, the buffer size must match Cairo's stride (usually `width * 4` aligned). PIL RGB (3 bytes/px) or RGBA (4 bytes/px) byte orders differ from Cairo's ARGB32 (BGR byte order on little-endian). **Fix:** use `create_from_png()` instead — save PIL image to temp PNG, load with Cairo. Or for performance, pre-convert all PIL images to PNG files once, then `create_from_png` each frame.
  ```python
  img = Image.open(f).convert("RGB")
  img.thumbnail((W, H), Image.LANCZOS)
  tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
  img.save(tmp.name)
  surf = cairo.ImageSurface.create_from_png(tmp.name)
  os.unlink(tmp.name)
  ```
  This avoids stride mismatch and byte-order issues entirely. Works on both ARM64 and x86_64.
  
## YouTube Frame Extraction for Backgrounds

When a user asks "tại sao không lấy ảnh từ video gốc?" (why not use frames from the source video?), do NOT silently switch to yt-dlp extraction without reviewing quality first.

**Workflow:** See `references/youtube-frame-extraction.md` for the full extraction + review workflow.

**Bottom line for most Vietnamese content (news, finance, politics):** Frames have TV logos, news tickers, lower-third graphics, and political banners that make them unusable for paper cutout style. Always inspect with Gemini Vision before committing. Pexels is the safer default.

**Exception:** Nature/travel vlogs or cinematic B-roll may be frame-worthy. Apply the threshold test from the reference.

### Examples
  
- **Animal video (Vietnamese, kids):** skill `animal-video-kids`. Demonstrates Vietnamese TTS (Nam Minh), Pexels animal images, sentence subtitles. 12 scenes, 8 backgrounds, 46s/1394 frames.
- **Grok 4.5 video (English, tech):** Pexels space/AI images, cyan accent color, 12 scenes, 55s/1628 frames.
- **Vietnamese TTS voices:** Use `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')` for male, `vi-VN-HoaiMyNeural` for female. Requires `edge-tts` pip package. Duration differs per voice
- **User Agent for downloads:** Pexels CDN blocks wget/curl/urllib. Always use `requests.get(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.pexels.com/"})`
- **TikTok affiliate short videos:** See `references/tiktok-affiliate-short.md` for 20s product-selling template with Pexels images/videos, price tag, CTA structure.
- **TikTok product URL parsing (CAPTCHA workaround):** See `references/tiktok-url-parsing.md`. When the user sends a `vt.tiktok.com/ZS...` product link, use Playwright to navigate to it — even if blocked by CAPTCHA, the `og_info` parameter in the redirect URL contains product title + image URL. Download with Referer header.
- **FLUX product images:** See `references/flux-affiliate-images.md`. Use `image_generate` tool for custom product photos when Pexels doesn't have the right product or user wants specific colors/styles.
- **TikTok product research (2026):** See `references/tiktok-product-research-2026.md` for conversion rates, impression data, and Pexels video keywords by product category — useful when user asks "sản phẩm gì bán chạy?" without specifying a product.

## Colab / Kaggle Render (alternative, 3-5x faster)

For faster rendering with 12-16GB RAM and x86 CPU:

- **Colab** (12GB RAM, 2 CPU cores): Upload `templates/vox-video-colab.ipynb` (created in July 2026 session). 30s for 1000 frames.
- **Kaggle** (16GB RAM, 4 CPU cores): Upload `templates/vox-video-kaggle.ipynb` (created in July 2026 session). ~15s for 1000 frames — twice as fast as Colab.
- **Limitations:** Both timeout after 1-12h idle. Colab = 12h, Kaggle = 9h. Cannot run background.
- **Setup:** Enable Internet in Kaggle Settings. Install pip deps each session (script handles it).

- Edge TTS supports Vietnamese voices automatically
- DejaVu font supports Vietnamese diacritics (ă, â, đ, ê, ô, ơ, ư)
- Pexels API key is universal — same key works for all languages
- Font size 30-32 at 540px render width fits ~28 Vietnamese chars per line
