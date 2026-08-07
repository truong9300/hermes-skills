# TikTok Shop Top Products 2026 (Affiliate Research)

Data compiled July 2026 from TikTok ad keyword insights and analyst reports. Conversion rate = CR, Impressions = reach.

## Top by Conversion Rate

| Product | CR | Impressions | Category |
|---------|----|-------------|----------|
| Home cleaning products | **35.23%** | 124K | Home |
| Oversized graphic t-shirts | **14.67%** | 774K | Apparel |
| Privacy tempered glass | **13.28%** | 7M | Tech |
| Toiletry bag | **9.60%** | 2M | Lifestyle |
| Posture corrector | **8.28%** | 1M | Health |
| Fragrance / perfume | **8.00%** | 34M | Beauty |

## Top by Impressions (Reach)

| Product | Impressions | CR | Category |
|---------|-------------|----|----------|
| Fragrance / perfume | 34M | 8.00% | Beauty |
| Wireless earbuds | 22M | 5.50% | Tech |
| Magnetic eyelashes | 16M | 5.32% | Beauty |
| Privacy tempered glass | 7M | 13.28% | Tech |
| Skincare kits | 7M | 2.75% | Beauty |

## Best for TikTok Affiliate Videos (Balance CR + Reach)

| Product | CR | Reach | Ease of Video |
|---------|----|-------|---------------|
| **Wireless earbuds** | 5.50% | 22M | ⭐⭐⭐ — Pexels has good videos |
| **Fashion/apparel (váy, áo)** | High | Always top | ⭐⭐⭐ — Pexels rich library |
| **Privacy screen protector** | 13.28% | 7M | ⭐⭐ — needs demo close-up |
| **Home cleaning** | 35.23% | 124K | ⭐⭐⭐ — satisfying before/after |
| **Fragrance** | 8.00% | 34M | ⭐⭐ — harder to show on camera |

## Vietnamese Market (TikTok Shop VN)

Categories trending on Vietnam TikTok Shop:
1. **Thời trang** (fashion) — always top seller, broad demographic
2. **Phụ kiện điện thoại** (phone accessories) — low cost, high impulse
3. **Mỹ phẩm** (cosmetics/skincare) — tutorial-friendly content
4. **Đồ gia dụng** (home goods) — satisfying demo videos
5. **Đồ ăn** (food/drinks) — snackable content, ASMR appeal

## 20s Affiliate Script Template

```python
sentences = [
    (0, 4,  "Hook: Bạn đang tìm [product] vừa tốt vừa rẻ?",         "TITLE"),
    (4, 8,  "Social proof: Đây là mẫu hot nhất TikTok hiện nay!",    "TRENDING"),
    (8, 12, "Features: Chất lượng cao, phù hợp mọi nhu cầu...",      "FEATURES"),
    (12, 15,"Use cases: Đi làm, đi chơi, tập gym đều ok.",           "VERSATILE"),
    (15, 20,"CTA: Link mua hàng ở bio. Ship COD toàn quốc!",         "BUY NOW"),
]
```

## Proven Scripts from Session (July 2026)

### Wireless Earbuds
```python
sentences = [
    (0, 4, "Bạn chán những sợi dây tai nghe rối tung?", "NGHE NHẠC KHÔNG DÂY"),
    (4, 8, "Tai nghe không dây chính là giải pháp!", "KHÔNG DÂY TIỆN LỢI"),
    (8, 12, "Âm thanh siêu hay, kết nối nhanh, pin siêu trâu.", "ÂM THANH CHẤT LƯỢNG"),
    (12, 16, "Đeo thoải mái, chạy bộ, tập gym đều ok.", "MỌI LÚC MỌI NƠI"),
    (16, 20, "Giá chỉ 199K. Link mua ở bio!", "MUA NGAY"),
]
# Colors: teal, gold, red, green, blue
```
**Pexels videos:** 6 portrait videos, concatenated. Keywords: `earbuds+wireless`, `headphone+music`, `earphone+fashion`.

### Polo Dress (TikTok Product Image Source + FLUX Background)
```python
sentences = [
    (0, 4, "Bạn đang tìm đầm vừa xinh vừa mát cho mùa hè?", "ĐẦM POLO XINH XẮN"),
    (4, 8, "Đầm dệt kim cổ polo hai tông màu cực chất!", "PHONG CÁCH HỌC ĐƯỜNG"),
    (8, 12, "Dáng ôm tôn eo, chất vải mềm mại thoáng mát.", "DÁNG ÔM CHUẨN"),
    (12, 16, "Đi học, đi chơi, dạo phố đều xinh.", "MẶC LÀ CHUẨN ĐẸP"),
    (16, 20, "Giá chỉ 199K. Link mua ở bio!", "MUA NGAY KẺO LỠ"),
]
# Colors: pink, gold, teal, red, blue
```
**Background options:**
- **FLUX image** (image_generate tool) — custom product photo, ~$0.03/image
- **TikTok product image** (see `references/tiktok-url-parsing.md`) — extract full-res via og_info origin-jpeg trick
- **Pexels video** — keywords: `fashion model`, `woman outfit`, `summer dress`

## TikTok Product Image Extraction (Full-Res)

When the user sends a `vt.tiktok.com/ZS...` product link, the og_info parameter in the redirect URL contains:
- `title`: product name (e.g. "Đầm dệt kim nữ tay ngắn cổ polo hai tông màu")
- `image`: thumbnail URL (260×260 WebP)

**Upgrade to full-res:** Replace `resize-webp:260:260.webp` with `origin-jpeg.jpeg` and strip extra params:
```python
thumb_url = og_info['image']
full_url = thumb_url.replace('resize-webp:260:260.webp', 'origin-jpeg.jpeg').split('?')[0]
# Produces 800×800+ JPEG
```
Download with `User-Agent: Mozilla/5.0` + `Referer: https://www.tiktok.com/` headers.
```python
sentences = [
    (0, 4, "Bạn đang tìm một chiếc váy vừa đẹp vừa giá rẻ?", "VÁY ĐẸP MỖI NGÀY"),
    (4, 8, "Đây là mẫu váy hot nhất TikTok hiện nay!", "TOP XU HƯỚNG"),
    (8, 12, "Chất liệu mềm mại, form dáng chuẩn, phù hợp mọi vóc dáng.", "CHẤT LƯỢNG CAO"),
    (12, 15, "Mặc đi làm, đi chơi, dự tiệc đều được.", "ĐA NĂNG"),
    (15, 20, "Link mua hàng ở bio. Ship COD toàn quốc!", "MUA NGAY"),
]
# Colors: red, gold, teal, green, blue
```
**Pexels images (static version):** 12 images from 6 queries × 2 per page. Keywords: `summer+dress+woman`, `elegant+dress+portrait`, `maxi+dress+fashion`, `floral+dress`, `satin+dress`, `women+fashion+outfit`.
**Pexels videos (motion version):** 1-2 longer videos (10-25s each), concatenated.

## ffmpeg Composite Command (Motion Video + Cairo Text Overlay)

**CRITICAL:** The overlay PNG alpha channel is discarded by ffmpeg unless `format=rgba` and `overlay:format=auto` are specified.

```bash
ffmpeg -y \
  -i bg_video_concat.mp4 \
  -framerate 30 -i overlay_frames/overlay_%05d.png \
  -i audio.mp3 \
  -filter_complex "[0:v]trim=0:20,setpts=PTS-STARTPTS,scale=540:960:flags=lanczos,fps=30[vbg];[1:v]format=rgba[over];[vbg][over]overlay=0:0:format=auto,scale=1080:1920:flags=lanczos[out]" \
  -map "[out]" -map 2:a \
  -c:v libx264 -crf 22 -preset ultrafast -c:a aac -shortest -pix_fmt yuv420p \
  output.mp4
```

**Option order:** All `-i` inputs come FIRST, then `-filter_complex`, then `-map`, then codec flags, then output filename. Audio is the 3rd input (index 2:a).

## Color Palettes by Product Category

| Category | Accent colors (5 scenes) |
|----------|--------------------------|
| Fashion/dress | Red, Gold, Teal, Green, Blue |
| Tech/earbuds | Teal, Gold, Red, Green, Blue |
| Beauty/makeup | Pink, Coral, Lavender, Gold, Rose |
| Home/cleaning | Mint, Sky, Sand, Green, Blue |
| Generic | Red, Teal, Gold, Green, Purple |

## Pexels Video Keywords by Product

| Product | Video search keywords |
|---------|----------------------|
| Wireless earbuds | `earbuds wireless`, `headphone music`, `earphone fashion` |
| Fashion (dress) | `dress fashion`, `woman fashion`, `elegant dress`, `maxi dress` |
| Magnetic eyelashes | `woman eyes makeup`, `eyelashes beauty` |
| Fragrance | `perfume bottle`, `fragrance fashion` |
| Home cleaning | `cleaning home`, `household chores`, `organization` |
| Phone accessories | `phone technology`, `mobile gadget`, `smartphone hands` |

Always use `orientation=portrait` for TikTok format. Prefer 720x1280 or 540x960 resolution.
