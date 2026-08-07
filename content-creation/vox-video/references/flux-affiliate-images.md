# FLUX Image Generation for Product Backgrounds

Use the `image_generate` tool (Nous subscription → FAL → FLUX 2 Klein 9B) to create product images directly, bypassing Pexels and TikTok searches.

## Cost
- 1024×1024: ~$0.012 (FLUX dev) / ~$0.03 (FLUX 2 Pro)
- 1080p: ~$0.03–0.045
- DeepSeek balance (same account): ~$19.74 remaining

## Prompt Pattern for Affiliate Products

```python
image_generate(
    prompt="Product photo of [ITEM] in [COLOR], [style] aesthetic, [color] background, "
           "soft studio lighting, 45-degree angle, TikTok ad style, high quality",
    aspect_ratio="portrait"  # for 9:16 TikTok vertical
)
```

For product shots, be specific about: color, background, angle, lighting style.

## Usage in Affiliate Video Pipeline
- Generate 1 FLUX image as primary background
- Use Cairo to add text overlay + karaoke + price tag
- Add subtle zoom animation (ken Burns) to make static image feel alive:
  ```python
  zoom = 1.0 + 0.02 * math.sin(sec * 0.3)
  ctx.translate(W/2, H/2); ctx.scale(zoom, zoom); ctx.translate(-W/2, -H/2)
  ```
- Result: 3-4MB, 20s video with custom product image background

## Vietnamese Historical Subjects (FLUX Required — Pexels Lacks These)

For Vietnamese historical/cultural subjects, **Pexels has NO accurate images**. Pexels returns generic Vietnamese scene photos (temples, ao dai, food) but not specific historical figures or artifacts. Always use FLUX generation for:

| Subject | Pexels Result | FLUX Prompt Suggestion |
|---------|--------------|----------------------|
| Trống đồng Đông Sơn | Drum festival (generic) | "Ancient Dong Son bronze drum of Vietnam, intricate traditional patterns carved on bronze, historical artifact, dark background, dramatic lighting" |
| Đền Hùng / Hùng Vương | Stone gate at Temple of Literature | "Hung King temple Viet Tri Phu Tho Vietnam, ancient architecture, misty mountains, traditional Vietnamese temple, green hills, cinematic lighting" |
| Hai Bà Trưng | Women in ao dai (not accurate) | "Trung Sisters Hai Ba Trung riding elephants in ancient Vietnam, female warriors leading army against invaders, traditional Vietnamese armor, dramatic battle scene, historical painting style" |

**Workflow:** Generate all 3 FLUX images first (portrait, ~$0.03 each), download to VPS, mix with Pexels real-photo images via cross-fade for variety.

## Limitations
- Cost: ~$0.01-0.03/image — not free but negligible for one-off videos
- Not suitable for bulk (use Pexels for >10 product video series)
