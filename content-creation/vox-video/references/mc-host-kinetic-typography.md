# MC Host Overlay + Kinetic Typography for 16:9 Videos

## Khi nào dùng
- Video cho YouTube (landscape 16:9, không phải Shorts/TikTok)
- User yêu cầu video "không giống slideshow"
- User muốn thêm "người dẫn chương trình" để tăng tương tác

## Kỹ thuật

### 1. MC Host Image (góc màn hình)

Dùng FLUX 2 (image_generate tool, ~$0.01-0.03) hoặc Pexels để tạo ảnh presenter:
- Giới tính: **chọn theo giọng** — nếu dùng Jenny (nữ) thì ảnh MC nữ, nếu dùng Guy (nam) thì MC nam
- Style: professional, business attire, clean background
- Kích thước: ~160x200px (oval cutout)

Oval cutout với PIL:
```python
from PIL import Image, ImageDraw

mc = Image.open("mc.png").convert("RGBA").resize((160, 200), Image.LANCZOS)
mask = Image.new("L", (160, 200), 0)
draw = ImageDraw.Draw(mask)
draw.ellipse([5, 5, 155, 195], fill=255)
mc.putalpha(mask)

# Convert PIL → Cairo surface
arr = bytearray(mc.tobytes())
mc_surf = cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, 160, 200)
```

### 2. MC Position per Scene (chuyển góc)

Thay đổi vị trí MC theo từng scene để tránh nhàm:

```python
mc_positions = [
    (W - 180, H - 230),  # Scene 1: Bottom-right
    (20, H - 230),       # Scene 2: Bottom-left
    (W - 180, 30),       # Scene 3: Top-right
    (20, 30),            # Scene 4: Top-left
    (W // 2 - 80, H - 230),  # Scene 5: Bottom-center
    (W - 180, H - 200),  # Scene 6: Bottom-right
]
```

### 3. Floating Animation

```python
bob = math.sin(sec * 1.5) * 5  # Gentle up/down
mc_fx = mc_x
mc_fy = mc_y + bob
```

### 4. Text tự động né MC

Khi MC ở bên trái → text dồn sang phải. Khi MC ở phải → text dồn sang trái.

### 5. Kinetic Typography (thay vì slideshow)

Các hiệu ứng làm video không giống slideshow:
- **Word-by-word reveal:** Từng dòng text xuất hiện với stagger delay 0.1-0.12s
- **Slide-up effect:** Text trượt lên từ 25px dưới
- **Zoom-in nhẹ:** Scale từ 0.8 → 1.0
- **Particle nền:** 30-40 hạt floating với sin wave
- **Radial glow:** Gradient chuyển động theo sin
- **Biểu đồ tự động vẽ:** Line chart kéo dần, bars tăng dần
- **Scene transition:** Cross-fade (không cut cứng)
- **Progress bar động:** Dưới đáy màn hình

## 16:9 Render Config

```python
W, H = 1280, 720  # Render resolution
# Upscale trong ffmpeg: -vf scale=1920:1080:flags=lanczos
```

## Performance Notes

- MC overlay (PIL→Cairo surface) làm chậm render ~30-40% so với text-only
- 1600 frames @ Cairo + MC ≈ 4-5 phút trên Samsung A245F
- Giải pháp: pre-convert MC surface 1 lần ngoài render loop (đã làm)
- Hoặc render trên VPS LowendViet (x86_64 nhanh hơn ~3x)
