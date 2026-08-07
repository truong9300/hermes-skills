# Pexels Image Download — Common Pitfalls

## The 27-Byte HTML Problem

When using `curl -sL -o image.jpg "URL"`, sometimes the file ends up as 27 bytes of HTML (error page) instead of a real JPEG.

### Symptoms
```bash
$ file seg_01.jpg
seg_01.jpg: ASCII text, with no line terminators   # <-- 27 bytes, HTML error
$ du -sh seg_01.jpg
4.0K    seg_01.jpg                                   # suspiciously small
```

### Causes
1. **Direct Pexels URL without download parameters** — Pexels requires specific query params
2. **URL too old / expired** — Pexels CDN links change
3. **Blocked by Cloudflare** — curl user-agent not accepted

### Fix: Use Correct URL Format

**Working format:**
```
https://images.pexels.com/photos/NNNN/pexels-photo-NNNN.jpeg?cs=srgb&dl=pexels-photo-NNNN.jpeg&w=640
```

Where `NNNN` is the photo ID.

### How to Find Working URLs

1. Open https://www.pexels.com in browser
2. Search for topic (e.g. "stock market", "office")
3. Click a photo
4. Right-click "Save image as" — copy the full URL
5. The URL format typically ends with `?cs=srgb&dl=pexels-photo-NNNNN.jpeg&w=640`

### Fallback Strategy

If download fails (27 bytes), DON'T retry indefinitely. Use PIL-generated backgrounds instead:

```python
from PIL import Image, ImageDraw, ImageFont

# Simple colored background
img = Image.new("RGB", (640,360), (20,30,50))
draw = ImageDraw.Draw(img)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
text = "No Image Available"
bbox = draw.textbbox((0,0), text, font=font)
draw.text(((640-(bbox[2]-bbox[0]))//2, (360-(bbox[3]-bbox[1]))//2), text, fill=(255,255,255), font=font)
img.save("images/seg_XX.jpg", quality=85)
```

### Quick Check Script

After downloading all images, run:
```bash
for f in images/*.jpg; do
    file "$f" | grep -q JPEG || echo "FAIL: $f"
done
```

### Working Test URLs (verified as of July 2026)

```
# Stock market / finance
https://images.pexels.com/photos/4386330/pexels-photo-4386330.jpeg?cs=srgb&dl=pexels-photo-4386330.jpeg&w=640
https://images.pexels.com/photos/4386350/pexels-photo-4386350.jpeg?cs=srgb&dl=pexels-photo-4386350.jpeg&w=640
https://images.pexels.com/photos/4386351/pexels-photo-4386351.jpeg?cs=srgb&dl=pexels-photo-4386351.jpeg&w=640

# Business / office
https://images.pexels.com/photos/534216/pexels-photo-534216.jpeg?cs=srgb&dl=pexels-photo-534216.jpeg&w=640
https://images.pexels.com/photos/3861969/pexels-photo-3861969.jpeg?cs=srgb&dl=pexels-photo-3861969.jpeg&w=640
https://images.pexels.com/photos/4348401/pexels-photo-4348401.jpeg?cs=srgb&dl=pexels-photo-4348401.jpeg&w=640

# Technology / data
https://images.pexels.com/photos/699122/pexels-photo-699122.jpeg?cs=srgb&dl=pexels-photo-699122.jpeg&w=640
https://images.pexels.com/photos/374747/pexels-photo-374747.jpeg?cs=srgb&dl=pexels-photo-374747.jpeg&w=640

# Vietnam / travel
https://images.pexels.com/photos/2860077/pexels-photo-2860077.jpeg?cs=srgb&dl=pexels-photo-2860077.jpeg&w=640

# General concept
https://images.pexels.com/photos/8776950/pexels-photo-8776950.jpeg?cs=srgb&dl=pexels-photo-8776950.jpeg&w=640
https://images.pexels.com/photos/1925536/pexels-photo-1925536.jpeg?cs=srgb&dl=pexels-photo-1925536.jpeg&w=640
```
