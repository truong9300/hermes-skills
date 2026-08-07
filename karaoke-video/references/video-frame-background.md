# Nền từ frame video YouTube (crop logo + Ken Burns + crossfade)

Khi cần nền karaoke có hình ảnh thật liên quan chủ đề (thay vì gradient), dùng **frame trích từ video YouTube** liên quan (vd video tài liệu/tin tức cùng chủ đề bài hát). Workflow đã kiểm chứng với bài "Tháng Bảy Gọi Tên Người" + video VTV24 79 năm Ngày Thương binh.

## 1. Tải video + trích frame
```bash
yt-dlp -f "best[height<=720]" -o "src.mp4" "https://youtube.com/watch?v=ID"
ffmpeg -y -i src.mp4 -vf "fps=1/4,scale=640:360" frames/frame_%03d.jpg
# fps=1/4 = 1 frame mỗi 4s → video 11 phút ≈ 174 frame
```

## 2. Chọn frame đẹp bằng contact sheet + vision
Đừng đoán frame nào đẹp — dựng contact sheet (lưới 4x3 / 5x2) rồi hỏi vision model:
```python
from PIL import Image
imgs = [Image.open(f) for f in files]  # 8-12 frame cách đều
w, h = imgs[0].size
sheet = Image.new('RGB', (w*4, h*3), (0,0,0))
for i, img in enumerate(imgs):
    sheet.paste(img, ((i%4)*w, (i//4)*h))
sheet.save('sheet.jpg')
```
Prompt vision: "Frame nào KHÔNG có ticker/logo/chữ chương trình, có nội dung X (nghĩa trang/nến/hoa...)? Liệt kê theo vị trí".

## 3. PITFALL: broadcast video có logo + ticker → phải CROP
Video tin tức VTV có: logo kênh (góc trên trái), banner/ticker chạy (đáy), logo chương trình (góc dưới). Các mức crop đã test trên 640x360:
- `crop=iw*0.85:ih*0.85` → **vẫn còn** ticker
- `crop=iw*0.72:ih*0.72` → **vẫn còn** "CHÀO BUỔI SÁNG" + ticker (overlay chương trình lớn hơn nghĩ)
- `crop=iw*0.60:ih*0.60` → ✅ **sạch hoàn toàn** (bỏ 20% mỗi cạnh)

Quy tắc: crop **cùng tỷ lệ** 2 chiều (`iw*0.60:ih*0.60`) để giữ aspect 16:9 — crop lệch tỷ lệ (vd `iw*0.90:ih*0.72`) làm méo khi scale. Khi nghi ngờ, crop 0.60 và **verify frame sau khi render** (vision) trước khi giao.

## 4. Ken Burns + crossfade nền (8 clip)
```python
# Mỗi ảnh: crop bỏ logo → scale lên → zoompan (zoom nhẹ + pan trái/phải xen kẽ)
filters = []
for i in range(8):
    direction = "left" if i % 2 == 0 else "right"
    x_expr = ("(iw-iw/zoom)/2 + (iw/zoom)*0.06*on/300" if direction == "left"
              else "(iw-iw/zoom)/2 - (iw/zoom)*0.06*on/300")
    z = "'min(1.0+0.0009*on,1.20)'"
    filters.append(
        f"[{i}:v]crop=iw*0.60:ih*0.60,scale=1920:1080,"
        f"zoompan=z={z}:d=1:x='{x_expr}':y='ih/2-(ih/zoom/2)':s=1280x720:fps=25,"
        f"trim=duration={DUR},setsar=1[v{i}]"
    )
# Crossfade 0.5s giữa các clip liên tiếp
parts = []
prev = "v0"
for i in range(1, 8):
    offset = i * (DUR - 0.5) - 0.5
    out = f"vx{i}" if i < 7 else "vout"
    parts.append(f"[{prev}][v{i}]xfade=transition=fade:duration=0.5:offset={offset:.2f}[{out}]")
    prev = out
vf = ";".join(filters) + ";" + ";".join(parts)
# ffmpeg -loop 1 -t DUR -i bgX.jpg (x8) -filter_complex vf -map [vout] ...
```
Dùng 8 ảnh (lặp 2 ảnh nếu chỉ có 6) → mỗi clip ~31s cho bài 4 phút. Note: zoompan x_expr với `min()` cần **escape dấu phẩy** hoặc dùng biểu thức không có min() — `z='min(...)'` có thể fail với "No such filter" → dùng z đơn giản `1+0.0009*on` và clamp bằng trim.

## 5. Burn ASS + audio
```bash
ffmpeg -y -i bg_final.mp4 -i song.mp3 \
  -vf "ass=karaoke_full.ass" \
  -c:v libx264 -preset ultrafast -crf 25 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest kv_final.mp4
```
Verify: extract frame giữa 1 Dialogue line → vision check (chữ hiện + không còn logo).
