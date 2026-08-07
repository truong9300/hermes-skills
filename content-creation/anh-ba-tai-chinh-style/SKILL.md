---
name: anh-ba-tai-chinh-style
description: "Làm video phong cách Anh Ba Tài Chính — tài chính cá nhân, tư duy làm giàu, vector illustration (Cairo), storytelling. Dạng video dài 15-30 phút, CTR cao, phù hợp đề xuất YouTube."
---

# Anh Ba Tài Chính Style — Cách Làm Video Tư Duy Làm Giàu

## 📊 Phân tích đối thủ (Anh Ba Tài Chính)
- **Thời lượng:** 15-30 phút (video dài = đề xuất cao)
- **Lượt xem:** 200K-1M views
- **Chi phí thực tế họ bỏ ra:** ~$300-500/video (thuê script + designer vector + editor motion)
- **CTR cao nhờ:** Tít gây tò mò, số (6 tư duy), "bí mật/giấu kín"
- **Retention tốt nhờ:** Kể chuyện + số liệu + giải pháp

## 📝 Cấu trúc nội dung (8 phần)

### 1. Mở đầu — Hook (0-3 phút)
- Câu hỏi đánh vào nỗi đau
- Sự thật tàn nhẫn
- Giới thiệu chủ đề
- Disclaimer

### 2-7. Sáu tư duy (mỗi tư duy 3-4 phút)
| # | Tư duy | Message chính |
|:-:|:-------|:-------------|
| 1 | Tự lực cánh sinh | Ngừng đổ lỗi, tự chịu trách nhiệm |
| 2 | Suy nghĩ độc lập | Không chạy theo đám đông |
| 3 | Khát khao + hành động | Kỷ luật > cảm hứng |
| 4 | Mở rộng kênh thu nhập | Tiết kiệm có giới hạn |
| 5 | Rủi ro có tính toán | Antifragile, lãi kép |
| 6 | Đòn bẩy tài chính | OPM, nợ tốt vs nợ xấu |

### 8. Kết luận (2-3 phút)
- Tổng kết + thông điệp cảm xúc
- Kêu gọi bình luận (số 1 / ô kê)
- Teaser video sau

## 🎬 Quy tắc visual (KHÔNG vi phạm)

1. **Scene có số liệu** → bắt buộc vẽ **chart** (line/bar matplotlib), không ảnh stock
2. **Scene không số** → nền liên quan nội dung (cờ quốc gia, map, icon)
3. **So sánh 2 quốc gia** → cờ đôi (VN trái, TH phải), không chồng lên nhau
4. **Scene mở đầu** → hiệu ứng động nhẹ (zoompan/Ken Burns) trên ảnh nền
5. **Chữ** → tiếng Việt có dấu, không tràn màn hình
6. **Karaoke** → ASS highlight trắng → vàng #E8A33D, font 48+

**Nghiêm cấm:** Nền đen trơn, ảnh stock chung chung (Pexels), Pillow cho background, chữ không dấu

## 🎨 Visual Style Guide

### Màu sắc
| Màu | Hex | Dùng cho |
|:----|:---:|----------|
| Vàng gold | `#C89933` | Nhấn mạnh, con số, biểu tượng |
| Xanh navy | `#1B2A4A` | Trang phục MC, nền |
| Xanh neon | `#00E676` | Số, hiệu ứng glow |
| Trắng | `#FFFFFF` | Chữ, subtitle |
| Đỏ | `#CC3333` | Cà vạt, cảnh báo |

### Nhân vật — MC Nữ (CRITICAL)
- **Kiểu:** Vector Cairo, flat design + gradient
- **Giới tính:** Nữ, vest xanh navy + áo trắng + cà vạt đỏ
- **Tóc:** Dài ngang vai, màu tối
- **Phụ kiện:** Hoa tai vàng nhỏ
- **Biểu cảm:** Nghiêm túc scene phân tích; cười nhẹ scene kết luận
- **Vị trí:** Góc trái/phải khung hình, scale 1.2-1.5x

### Font chữ
- Sans-serif: `Be Vietnam Pro`, `Montserrat`
- Bold (700) cho tiêu đề, size 24-48px
- 16-18px cho caption phụ

## 🖼 Vẽ Scene Bằng Cairo (không Pillow)

**LUÔN dùng Cairo (cairocffi).** User yêu cầu rõ: "Xài cairo không pillow". `cairocffi` dễ cài hơn `pycairo`.

Xem `scripts/cairo_scenes_demo.py` cho code đầy đủ.

### Hàm Cairo cốt lõi
```python
import cairocffi as cairo, math
def gradient_bg(ctx, c1, c2): ...
def draw_mc_nu(ctx, x, y, scale=1.0): ...
def gold_text(ctx, text, x, y, size=22): ...
def white_text(ctx, text, x, y, size=16): ...
```

## 💰 Chi Phí

| Hạng mục | Giá |
|:---------|:----|
| Script + edge-tts + Cairo + nhạc | $0 |
| **FLUX 2 Klein 4B** (OpenRouter, 12 scene) | **$0.17** |
| **Recraft V4.1 Vector** (12 SVG) | **$0.96** |
| ABTC thật (thuê người) | **$300-500** |

Khán giả thích **vector illustration > ảnh AI** vì cảm giác chuyên nghiệp. Chỉ dùng FLUX cho nền/cảnh phụ.

## 📁 Tài liệu kèm
- `references/image-gen-pricing.md` — Bảng giá các model
- `references/cairo-female-mc.md` — Code vẽ MC nữ
- `references/cairo-mc-scenes.md` — Công thức 8 scene đã duyệt (MC + yếu tố + text, pitfall font/py3.11)
- `scripts/cairo_scenes_demo.py` — 8 scene mẫu đầy đủ
