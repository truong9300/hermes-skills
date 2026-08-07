# Free Image Hosting for AI Video Generation

When using `video_generate` tool (image-to-video via Pixverse/LTX), the `image_url` parameter requires a **publicly accessible HTTPS URL**. Local files and localhost URLs don't work.

## Works (tested July 2026)

### uguu.se (recommended)

```
curl -s -F "files[]=@image.jpg" https://uguu.se/upload
# Returns: {"success":true, "files":[{"url":"https://n.uguu.se/XXXX.jpg"}]}
```

- Instant upload, no signup
- Files expire after ~24h (long enough for single video gen)
- Accepts up to ~100MB

### tmpfiles.org (fallback)

```
curl -s -F "file=@image.jpg" https://tmpfiles.org/api/v1/upload
# Returns: {"status":"success","data":{"url":"https://tmpfiles.org/XXXX/image.jpg"}}
```

- Also free, no signup
- Uses direct download URL (not the shared preview page)
- Slower than uguu.se

## Does NOT work

| Service | Reason | 
|---------|--------|
| **0x0.st** | Uploads disabled (AI botnet spam, no ETA) |
| **imgur API** | Anonymous upload blocked, requires OAuth |
| **file.io** | CAPTCHA required |
| **Local VPS (port 5000/8080)** | VPS firewall blocks external access |
| **Pexels** | Upload API is for contributors only, not a generic file host |

## How to integrate

```python
import requests, json

# 1. Upload image
with open("image.jpg", "rb") as f:
    r = requests.post("https://uguu.se/upload", files={"files[]": f})
    url = r.json()["files"][0]["url"]
    print(f"Temp URL: {url}")

# 2. Use with video_generate
# Pass url as image_url or reference_image_urls
# video_generate(image_url=url, ...)
```

## Cleanup

Files auto-expire. No manual cleanup needed.
