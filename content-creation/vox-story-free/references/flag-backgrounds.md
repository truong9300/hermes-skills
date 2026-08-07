# Flag Backgrounds cho Non-Chart Scenes

Khi scene không có số liệu (không chart), **PHẢI** tạo background liên quan nội dung. CấM màn hình đen.

## Flag colors

```python
VN_RED = (218, 37, 29)
VN_YELLOW = (255, 255, 0)
TH_RED = (165, 25, 49)
TH_WHITE = (244, 245, 248)
TH_BLUE = (36, 45, 97)
```

## Draw VN flag (red + yellow star)

```python
from PIL import Image, ImageDraw
import math

def draw_vn_flag(img):
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 640, 360], fill=VN_RED)
    cx, cy = 320, 180
    pts = []
    for i in range(10):
        angle = math.pi/2 - i * math.pi/5
        r = 60 if i % 2 == 0 else 25
        pts.append((cx + r*math.cos(angle), cy - r*math.sin(angle)))
    draw.polygon(pts, fill=VN_YELLOW)
```

## Draw TH flag (5 stripes)

```python
def draw_th_flag(img):
    draw = ImageDraw.Draw(img)
    h = 360
    stripes = [
        (0, h//6, TH_RED), (h//6, h*2//6, TH_WHITE),
        (h*2//6, h*4//6, TH_BLUE), (h*4//6, h*5//6, TH_WHITE),
        (h*5//6, h, TH_RED)
    ]
    for y1, y2, color in stripes:
        draw.rectangle([0, y1, 640, y2], fill=color)
```

## Split flag (2 flags side by side — không chồng lên nhau)

```python
def draw_split_flag(img, left_fn, right_fn):
    """left_fn và right_fn nhận Image và vẽ cờ lên đó"""
    left = Image.new("RGB", (320, 360))
    right = Image.new("RGB", (320, 360))
    left_fn(left)
    right_fn(right)
    img.paste(left, (0, 0))
    img.paste(right, (320, 0))
```

## Add text overlay trên nền cờ

```python
def add_text(img, text, font, y_offset=0):
    draw = ImageDraw.Draw(img)
    # Word wrap cho 640px width
    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] > 580:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))
    # Vẽ text với shadow
    y = (360 - len(lines) * 44) // 2 + y_offset
    for l in lines:
        bbox = draw.textbbox((0, 0), l, font=font)
        x = (640 - (bbox[2] - bbox[0])) // 2
        draw.text((x+2, y+2), l, fill=(0,0,0), font=font)  # shadow
        draw.text((x, y), l, fill=(255,255,255), font=font)
        y += 44
```

## Opening scene animation (animated flag)

Scene mở đầu (cờ đôi) cần hiệu ứng động — dùng ffmpeg zoompan:

```bash
# Tạo ảnh cờ đôi → clip động
ffmpeg -y -loop 1 -i images/split_flag.png \
  -vf "zoompan=z=zoom+0.005:x=iw/2-(iw/zoom/2):y=ih/2-(ih/zoom/2):d=342,scale=640:360" \
  -t 11.4 -c:v libx264 -crf 22 -preset ultrafast -pix_fmt yuv420p clips/clip_0001.mp4
```

Sau đó concat thủ công (vì render pipeline sẽ ghi đè clip_0001):
```bash
ffmpeg -f concat -safe 0 -i clips/clips.txt -c copy out/video_silent.mp4
```

## Việt Nam scenes

| Scene nói về | Dùng nền |
|:-------------|:---------|
| Việt Nam | 🇻🇳 `draw_vn_flag(img)` |
| Thái Lan | 🇹🇭 `draw_th_flag(img)` |
| Cả hai | 🏳️ `draw_split_flag(img, draw_vn_flag, draw_th_flag)` |
| Disclaimer | Nền tối (20,20,30) + text trắng |

## Lưu ý

- Text phải viết trong file `.py` (Unicode-safe) rồi scp lên VPS
- KHÔNG gõ Vietnamese text trong bash command — sẽ bị mojibake
- DejaVu Sans hỗ trợ Vietnamese (kiểm tra: `fc-list | grep dejavu`)
- Font size 32-36 cho 640px width, word-wrap ở 580px
- Luôn thêm text shadow (đen +2px) để đọc được trên mọi nền
