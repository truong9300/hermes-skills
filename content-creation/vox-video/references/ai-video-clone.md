# AI Video Clone — Replace Host Face

When the user wants to "clone" a TikTok video by replacing the original host's face with a FLUX-generated model, without being able to download the original video (TikTok blocks yt-dlp / CAPTCHA).

## When to Use

User says: "làm video này chỉ thay đổi mặt người dẫn, còn lại clone" (make this video, just change the host's face, clone everything else).

## The Problem

1. **Cannot download original TikTok video** — yt-dlp blocked, Playwright CAPTCHA, TikTok oEmbed only returns thumbnail
2. **Face swap is GPU-intensive** — InsightFace/inswapper needs GPU, won't run on 2GB CPU VPS
3. **Need the same script/content** but with a different presenter

## The Solution: 3-Step Rebuild

Instead of face-swapping the original video, **recreate the video from scratch** with a new AI-generated host.

### Step 1: Generate Host Face (FLUX)

```python
image_generate(
    aspect_ratio="portrait",
    prompt="Professional Vietnamese male presenter, white shirt, library background, friendly smile, high quality portrait"
)
```

Save the resulting URL for Step 2.

### Step 2: Animate Host Talking (Pixverse V6)

```python
# Upload host image to temp public host (uguu.se)
# Then use image-to-video:
video_generate(
    image_url="https://n.uguu.se/host_image.jpg",  # FLUX output
    prompt="Vietnamese male teacher talking and gesturing naturally, explaining educational content, friendly expression, professional presentation",
    duration=5,
    resolution="720p"
)
```

### Step 3: Combine with Cairo Overlay + TTS

1. Loop the 5s AI clip to fill full video duration
2. Overlay TTS voiceover (same script as original TikTok)
3. Add karaoke subtitles + title bar + progress bar
4. Scale to 1080p

### Cost

| Component | Cost |
|-----------|------|
| FLUX host image | ~$0.015 |
| Pixverse 5s clip | ~$0.025 |
| Cairo render + TTS | $0 |
| **Total per video** | **~$0.04** |

### Limitations

- The AI host doesn't lip-sync with the TTS audio (Pixverse generates generic talking motion)
- The 5s clip loops — host repeats the same gesture
- No exact facial expression matching with specific words
- Good enough for faceless/anonymous channels where the host is a "character", not a real person
