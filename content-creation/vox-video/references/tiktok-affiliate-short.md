# TikTok Affiliate Short Video Template (20s)

Use for product-selling TikTok/UGC-style affiliate content. Vietnamese voice + Pexels product images + karaoke subtitles + price tag.

## Script Structure (20 seconds = 600 frames @ 30fps)

```python
sentences = [
    (0, 4, "Hook question addressing pain point...", "TITLE"),
    (4, 8, "Show the product as trending/hot...", "TRENDING"),
    (8, 12, "Highlight 2-3 key features...", "FEATURES"),
    (12, 15, "Multiple use cases...", "VERSATILE"),
    (15, 20, "Call to action + price...", "BUY NOW"),
]
```

## With Motion Video Background (Pexels Video Clip)

For more engaging TikTok content, replace static images with portrait-oriented stock video:

### Workflow

1. **Download videos** from Pexels (see vox-video SKILL.md §3b)
2. **Pick one video** that covers the full 20s, or concatenate 2 clips with ffmpeg concat
3. **Render Cairo overlay frames** — transparent bg (no paint), only: title bar, karaoke subtitle, price tag, progress bar. Add semi-transparent dark gradient at bottom for text readability:
   ```python
   for i in range(250):
       a = (i/250) * 0.5
       ctx.set_source_rgba(0, 0, 0, a)
       ctx.rectangle(0, H-250+i, W, 1)
       ctx.fill()
   ```
4. **Composite with ffmpeg overlay**:
   ```bash
   ffmpeg -y \
     -i bg_video.mp4 \
     -framerate 30 -i overlay_%05d.png \
     -i audio.mp3 \
     -filter_complex "[0:v]trim=0:20,setpts=PTS-STARTPTS,scale=540:960,fps=30[vbg];\
                       [1:v]format=rgba[over];[vbg][over]overlay=0:0:format=auto,scale=1080:1920[out]" \
     -map "[out]" -map 2:a \
     -c:v libx264 -crf 22 -preset ultrafast -c:a aac -shortest -pix_fmt yuv420p \
     output.mp4
   ```

### Concatenating Short Video Clips

When no single Pexels video covers the full 20s, concatenate multiple clips:

```bash
# Create concat file listing
for f in /path/to/clips/*.mp4; do echo "file '$f'" >> /tmp/concat.txt; done

# Concatenate, trim to 20s, extract frames
ffmpeg -y -f concat -safe 0 -i /tmp/concat.txt \
  -t 20 -vf "scale=540:960:flags=lanczos,fps=30" \
  -frames:v 600 -q:v 2 bg_dir/bg_%05d.jpg
```

Then use the extracted JPG frames as Cairo backgrounds (render each frame with the image painted as full-viewport bg + text/graphics overlay on top).

### Benefits over static images
- Higher engagement (motion captures attention)
- No bg_idx mapping needed (single video loop)
- No paper texture or gradient overlay required

| Scene | Duration | Content | Visual |
|-------|----------|---------|--------|
| Hook | 0-4s | Question: "Bạn đang tìm X?" | Product image top, title bar |
| Social Proof | 4-8s | "Hot nhất TikTok" | Different product angle |
| Features | 8-12s | "Chất liệu, form dáng, phù hợp..." | Detail shot |
| Use Cases | 12-15s | "Đi làm, đi chơi, dự tiệc" | Lifestyle image |
| CTA | 15-20s | "Link bio, ship COD! CHỈ XXXK" | Price tag, progress bar |

## Pexels Image Search

```bash
PEXELS_KEY='...'
for query in 'product+keyword+portrait' 'alternative+keyword'; do
  curl -s "https://api.pexels.com/v1/search?query=$query&per_page=2&orientation=portrait" \
    -H "Authorization: $PEXELS_KEY" | python3 -c "
import json,sys
data=json.load(sys.stdin)
for p in data.get('photos',[]):
    print(p['src']['medium'], 'bg_'+str(p['id'])+'.jpg')
" | while read url name; do
    curl -sL -o "bg_dir/$name" -H 'Referer: https://www.pexels.com/' \
      -H 'User-Agent: Mozilla/5.0' "$url"
  done
done
```

## Render Loop (Cairo)

Key elements per frame:
1. **Paper background** `(0.96, 0.94, 0.90)`
2. **Product image** — rounded rect (r=20-24), centered top half, gradient fade at bottom
3. **Top accent bar** (4px) matching scene color
4. **Title bar** — colored rect with white text, fades in over 15%
5. **Karaoke subtitle** — centered, 28px font, current word orange, max 2 lines
6. **Price tag** — accent-colored rect bottom-center "CHỈ XXXK"
7. **Progress bar** — bottom edge

## Image Handling (Cairo)

**Do NOT use `create_for_data()`** — buffer stride mismatch on x86_64. Use the PNG bridge:

```python
from PIL import Image
import tempfile, cairocffi as cairo

img = Image.open(path).convert("RGB")
img.thumbnail((W, H), Image.LANCZOS)
tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
img.save(tmp.name)
surf = cairo.ImageSurface.create_from_png(tmp.name)
os.unlink(tmp.name)
```

## Colors

```python
accent_colors = [
    (0.78, 0.27, 0.20),  # red - urgency
    (0.85, 0.65, 0.13),  # gold - premium
    (0.20, 0.55, 0.55),  # teal - trust
    (0.50, 0.70, 0.30),  # green - buy
    (0.80, 0.40, 0.20),  # orange - action
]
```
