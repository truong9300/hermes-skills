# AI Video Pipeline: FLUX + Pixverse + Cairo

End-to-end pipeline for creating TikTok affiliate videos with AI-generated model, product, and background:

```
TikTok link → og:image → FLUX model → Pixverse video → Cairo overlay
```

## Pipeline Steps

### Step 1: Extract Product Image from TikTok
```
TikTok product URL → Playwright → og_info → origin-jpeg trick → 800×800 image
```
See `references/tiktok-url-parsing.md` for details.

### Step 2: Generate Model with FLUX
Use `image_generate` tool to create a model holding the product:
```
image_generate(
    prompt="Người mẫu nữ châu Á cầm [PRODUCT], phong cách studio, nền sáng",
    aspect_ratio="portrait"
)
```
Cost: ~$0.01-0.03/image (FAL via Nous sub).

### Step 3: Generate Background Scene
Get a suitable background from Pexels (free, ~25K credits):
```python
r = requests.get('https://api.pexels.com/v1/search?query=living+room&per_page=1&orientation=portrait',
    headers={'Authorization': PEXELS_KEY})
url = r.json()['photos'][0]['src']['large']
```

### Step 4: AI Video with 3 Reference Images
Use `video_generate` tool with 3 reference images to produce a 5s video clip:
```python
video_generate(
    image_url=model_image,           # FLUX-generated model
    reference_image_urls=[           # style/context references
        background_image_url,        # living room / scene
        product_image_url,           # earbuds / product
    ],
    prompt="Người mẫu cầm [PRODUCT] trong phòng khách hiện đại...",
    duration=5,
    aspect_ratio="9:16",
    resolution="720p"
)
```
- Backend auto-selects best model (Pixverse V6, LTX 2.3, etc.)
- Cost: ~$0.005/s = ~$0.025/5s video (Pixverse via FAL)
- 3 references guide: background style, product appearance, model pose

### Step 5: Cairo Overlay → Final Video
Loop the 5s AI video to fill 20s, then overlay with Cairo:
```bash
# Loop 5s video 4x to fill 20s
ffmpeg -y -stream_loop 3 -i ai_video.mp4 -vf "scale=540:960,fps=30" -frames:v 600 bg_frames/bg_%05d.jpg

# Cairo render with text + karaoke + price + TTS → final frame sequence
# ffmpeg stitch:
ffmpeg -y -framerate 30 -i frames/frame_%05d.png -i audio.mp3
  -c:v libx264 -crf 22 -preset ultrafast -vf scale=1080:1920
  -c:a aac -shortest -pix_fmt yuv420p final.mp4
```

## Total Cost per 20s Affiliate Video

| Step | Tool | Cost |
|------|------|------|
| Product image | TikTok / oEmbed | $0 |
| Background scene | Pexels | $0 |
| Model image | FLUX (FAL) | ~$0.02 |
| AI video 5s | Pixverse (FAL) | ~$0.025 |
| Text overlay | Cairo + ffmpeg (VPS) | $0 |
| **Total** | | **~$0.045-0.055** |

## When to Use vs. Pure Cairo

| Scenario | Recommended |
|----------|------------|
| User wants realistic human model | AI pipeline (FLUX + Pixverse) |
| User wants product-only (no model) | Pure Cairo + Pexels ($0) |
| User wants VOX paper style | Pure Cairo ($0) |
| Budget-conscious / high volume | Pure Cairo + Pexels ($0) |
