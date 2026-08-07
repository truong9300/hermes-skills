# Economic Comparison Video — Vietnam vs Thailand Pattern

## Cấu trúc video so sánh kinh tế 2 quốc gia

### Script structure
1. Hook — câu hỏi "ai hơn ai?" → Cờ đôi + zoompan animation
2. **GDP growth — Line chart** (quan trọng nhất)
3. Bình luận khoảng cách thu hẹp → Cờ VN + text
4. **FDI — Bar chart**
5. **Xuất khẩu — Bar chart**
6. **Du lịch — Bar chart** (bên kia dẫn đầu)
7. **Nợ/Dân số — Bar chart**
8-10. Phân tích thêm → Cờ + text
11-12. Kết luận + Disclaimer → Nền tối + text

### Chart data CSVs

**GDP growth** (`data/gdp_data.csv`):
```csv
year,vietnam,thailand
2021,366,506
2022,406,528
2023,433,540
2024,470,548
2025,506,565
```
Chart: `line`, x=`year`, series=`["vietnam","thailand"]`

**Single comparison** (`data/fdi_data.csv`):
```csv
category,vietnam
"Vietnam FDI",28
"Thailand FDI",15
```
Chart: `bar`, name=`category`, value=`vietnam`

### Background generation (PIL)

```python
from PIL import Image, ImageDraw, ImageFont

# VN flag: đỏ + sao vàng
vn = Image.new("RGB", (640,360), (218,37,29))
draw = ImageDraw.Draw(vn)
import math
cx, cy = 320, 180
pts = []
for i in range(10):
    angle = math.pi/2 - i * math.pi/5
    r = 60 if i % 2 == 0 else 25
    pts.append((cx + r * math.cos(angle), cy - r * math.sin(angle)))
draw.polygon(pts, fill=(255,255,0))

# TH flag: 5 sọc ngang
th = Image.new("RGB", (640,360))
draw = ImageDraw.Draw(th)
stripes = [(0,60,(165,25,49)), (60,120,(244,245,248)), (120,240,(36,45,97)), (240,300,(244,245,248)), (300,360,(165,25,49))]
for y1,y2,c in stripes:
    draw.rectangle([0,y1,640,y2], fill=c)

# Split flag: VN trái, TH phải (KHÔNG overlap)
split = Image.new("RGB", (640,360))
split.paste(vn.crop((0,0,320,360)), (0,0))
split.paste(th.crop((320,0,640,360)), (320,0))

# Add text
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
draw = ImageDraw.Draw(split)
draw.text((60,280), "Việt Nam vs Thái Lan", fill=(255,255,255), font=font)
```

### Animated intro flag
Tạo thủ công sau khi pipeline render:

```bash
rm -f clips/clip_0001.mp4  # xoá clip static do pipeline tạo
ffmpeg -y -loop 1 -i images/split_flag.png \
  -vf "zoompan=z=zoom+0.005:x=iw/2-(iw/zoom/2):y=ih/2-(ih/zoom/2):d=342,scale=640:360" \
  -t 11.4 -c:v libx264 -crf 22 -preset ultrafast clips/clip_0001.mp4
```

### Final assembly (thủ công)
```bash
# 1. Render pipeline chạy clips + concat
# 2. Tạo animated clip_0001 thủ công
# 3. Concat thủ công:
ffmpeg -y -f concat -safe 0 -i clips/clips.txt -c copy out/video_silent.mp4
# 4. Final pass:
ffmpeg -y -i out/video_silent.mp4 -i audio/voice.wav -i images/tiger_cutout_2x.png \
  -filter_complex "[0:v][2:v]overlay=W-w-25:25[vt];[vt]ass=out/subs.ass[vout]" \
  -map "[vout]" -map 1:a -c:v libx264 -crf 28 -preset ultrafast -c:a aac \
  -shortest -movflags +faststart out/final_animated.mp4
```

### Pexels download lưu ý
- curl đến Pexels thường bị redirect → HTML error (27 bytes)
- Cần URL dạng `...?cs=srgb&dl=pexels-photo-NNNN.jpeg&w=640`
- Fallback: PIL background (cờ, màu + text)
- Wikimedia flag: dùng jsdelivr CDN (`https://cdn.jsdelivr.net/gh/lipis/flag-icons/flags/4x3/vn.svg`)
- SVG không render trực tiếp trong ffmpeg → convert PIL

### Performance
- Mỗi chart clip: ~15-30s trên VPS 1 core
- 5 chart = ~2-3 phút render
- Solid color / flag backgrounds: ~0.1s mỗi clip
