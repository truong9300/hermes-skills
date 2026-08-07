# Background Images With PIL (cho scene không chart)

Khi không có ảnh phù hợp (Pexels fail, không có stock video), dùng PIL tạo background có text.

## Template

```python
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (640,360), (20,30,50))  # (R,G,B)
draw = ImageDraw.Draw(img)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)

text = "Việt Nam vs Thái Lan - Kinh tế 5 năm"

# Word wrap (max width 600px)
words = text.split()
lines, line = [], []
for w in words:
    test = " ".join(line + [w])
    bbox = draw.textbbox((0,0), test, font=font)
    if bbox[2] > 600:
        lines.append(" ".join(line))
        line = [w]
    else:
        line.append(w)
if line:
    lines.append(" ".join(line))

# Center vertically
y = (360 - len(lines) * 42) // 2
for l in lines:
    bbox = draw.textbbox((0,0), l, font=font)
    x = (640 - (bbox[2]-bbox[0])) // 2
    draw.text((x, y), l, fill=(255,255,255), font=font)
    y += 44

img.save("images/bg_01.jpg", quality=90)
```

## Màu nền gợi ý

| Ngữ cảnh | RGB | 
|----------|:---:|
| Việt Nam | (218,37,29) - đỏ |
| Thái Lan | (36,45,97) - xanh đậm |
| Kinh tế, tăng trưởng | (30,80,30) - xanh lá |
| Cảnh báo | (80,30,30) - đỏ sẫm |
| Thông tin, trung tính | (30,30,80) - xanh dương |
| Disclaimer | (20,20,20) - đen |

## Chú ý
- Font size: 28-36 cho 640x360
- Bắt buộc word-wrap nếu text > 20 ký tự
- Tiếng Việt có dấu: dùng Unicode escapes trong Python script (`\u1ec7` thay vì tự gõ)
