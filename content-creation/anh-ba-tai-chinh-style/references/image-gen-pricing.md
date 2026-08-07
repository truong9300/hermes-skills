# Image Gen Model Pricing (OpenRouter / FAL) — July 2026

## Vector Illustration (Style ABTC)

| Model | Giá/ảnh | Output | Chất lượng |
|:------|:-------:|:------:|:----------:|
| **Cairo tự vẽ** (cairocffi) | **$0** | PNG | Vector thô, tùy chỉnh |
| **FLUX 2 Klein 4B** (OpenRouter) | **$0.014** | PNG 1MP | Raster đẹp, rẻ nhất |
| **FLUX 2 Pro** (OpenRouter) | $0.03 | PNG | Chất lượng cao hơn Klein |
| **Recraft V4.1 Vector** (OpenRouter) | **$0.08** | SVG | Vector thật, chỉnh được |
| **Recraft V4.1 Pro Vector** (OpenRouter) | $0.30 | SVG | Vector cao cấp |
| **Seedream 4.5** (OpenRouter) | $0.04 | PNG | ByteDance, tạm ổn |
| **GPT Image 1 Mini** (OpenRouter) | ~$0.10 | PNG | OpenAI, cần API key |
| **GPT Image 2** (OpenRouter) | $8/M tok | PNG | Đắt, ~$1-2/ảnh |

## Video Generation

| Model | Giá | Ghi chú |
|:------|:---:|---------|
| **LTX 2.3 text-to-video** (FAL) | $0.06/s @1080p | $4.80 cho 80s video |
| **LTX 2.3 image-to-video** (FAL) | $0.06/s @1080p | $0.35 cho 5s clip |
| **PixVerse** (API) | ~$0.30-0.45/video | Tạo video, không ảnh |

## Budget cho 1 video ABTC (12 scene)

| Cách | Giá | Ghi chú |
|:-----|:---:|---------|
| Cairo toàn bộ | **$0** | Miễn phí, chất lượng thô |
| FLUX 2 Klein 4B | **$0.17** | Rẻ + đẹp |
| Recraft V4.1 Vector | **$0.96** | SVG vector chuyên nghiệp |

## So sánh với kênh ABTC thật

| Khoản mục | ABTC (thuê) | Pipeline tự động |
|:----------|:-----------:|:----------------:|
| Script | $150-300 | $0 (AI) |
| Thiết kế | $200-400 | $0-0.96 |
| Dựng video | $200-400 | $0 (ffmpeg) |
| Giọng đọc | $50-100 | $0 (edge-tts) |
| **Tổng** | **$300-500** | **$0-1** |

Pipeline rẻ hơn **300-500 lần**.

## Ghi chú

- FLUX 2 Klein 4B là model rẻ nhất cho ảnh chất lượng tốt qua OpenRouter
- Recraft V4.1 Vector ra SVG thật, có thể chỉnh sửa sau
- LTX chỉ nên dùng cho hiệu ứng chuyển động ngắn, không làm video dài
- Khán giả tài chính thích **vector illustration** hơn ảnh AI thật vì cảm giác chuyên nghiệp
