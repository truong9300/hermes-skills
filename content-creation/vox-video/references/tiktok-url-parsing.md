# TikTok Product URL Parsing (CAPTCHA Workaround)

When TikTok blocks Playwright/headless access with a "Security Check" CAPTCHA, product info is still embedded in the redirect URL's `og_info` parameter.

## Technique
1. Navigate to `vt.tiktok.com/ZSxxx` short URL
2. Wait for redirect to `www.tiktok.com/view/product/...` full URL
3. Parse `og_info` JSON from URL query params even though page shows CAPTCHA

```python
import urllib.parse, json
parsed = urllib.parse.urlparse(page.url)
params = urllib.parse.parse_qs(parsed.query)
og_info = json.loads(urllib.parse.unquote(params['og_info'][0]))
product_title = og_info['title']
product_image_url = og_info['image']
```

## Download
Headers required: `User-Agent: Mozilla/5.0` + `Referer: https://www.tiktok.com/`
Images come as WebP (~260x260), convert with Pillow for Cairo use.

## Full-Size Image Trick

The `og_info` image URL uses `resize-webp:260:260.webp` which limits to 260×260. Get full-res (800×800+):
1. Change `resize-webp:260:260.webp` → `origin-jpeg.jpeg`
2. Strip query params after `?` (or keep only `dr=15582`)

```python
url = og_info['image']
full_url = url.replace('resize-webp:260:260.webp', 'origin-jpeg.jpeg').split('?')[0]
# Result: https://p16-oec-sg.ibyteimg.com/.../FILE_ID~tplv-aphluv4xwc-origin-jpeg.jpeg
```

Download with `User-Agent: Mozilla/5.0` + `Referer: https://www.tiktok.com/` headers.

## Alternative: Playwright + oEmbed API (when og_info is empty)

For **video links** (not product pages) where og_info param doesn't exist, use TikTok's oEmbed endpoint — no CAPTCHA, no auth:

```python
r = requests.get(f'https://www.tiktok.com/oembed?url=https://www.tiktok.com/@{username}/video/{video_id}', 
    headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.tiktok.com/'})
data = r.json()
author = data['author_name']        # e.g. "Lisa Boutique"
thumbnail_url = data['thumbnail_url'] # HD thumbnail image
```

The oEmbed API returns the video's cover image (thumbnail), author name, and HTML embed code without requiring login or solving CAPTCHA.

## Limitations
- Product links: og_info image is 260×260 thumbnail — use origin-jpeg trick for full-res
- Video links (oEmbed): thumbnail quality is ~486×648 HD, usable as background but may be cropped
- CAPTCHA still prevents automated browsing — only pre-CAPTCHA HTML metadata is accessible
