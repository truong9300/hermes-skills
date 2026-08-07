# Frame Extraction từ Video YouTube Cho Review/Commentary

## 1. Download video 720p (đủ sắc nét)

```bash
yt-dlp -f 136+140 --no-playlist -o "source_hd.mp4" "URL"
# 136 = 720p h264 video, 140 = AAC audio
```

**Không dùng** `-f "worst[height<=144]"` — frame sẽ mờ (256x144).

## 2. Extract frames tại các thời điểm chiến lược

```bash
# Thường: 13 frame, mỗi ~100s, **854x480** (sắc nét hơn)\nfor i in 1 2 3 4 5 6 7 8 9 10 11 12 13; do\n  t=$((i*100+30))\n  ffmpeg -y -ss $t -i source_hd.mp4 \\\n    -frames:v 1 -q:v 2 -s 854x480 \\\n    "source_$(printf '%02d' $i).jpg"\ndone
```

## 3. Mapping scene → source frame

Dựa trên transcript để chọn frame đúng nội dung:

```python
# Từ transcript, xác định timestamp của mỗi topic
# rồi gán source frame tương ứng
src_map = {
  1: "source_01.jpg",  # Hook/intro
  2: "source_02.jpg",  # Main point 1
  3: "source_03.jpg",  # ...
}
```

## 4. Tỷ lệ ảnh thật vs AI

| Loại video | Ảnh thật | FLUX AI | Ghi chú |
|-----------|:--------:|:-------:|---------|
| Review/React | **80-100%** | 0-20% | User muốn thật, hạn chế AI |
| Kể chuyện lịch sử | 30-50% | 50-70% | Không có footage gốc |
| Finance concept | 0% | 80-100% | Cần chart + biểu đồ |

## 5. Xử lý ảnh mờ

Nếu ảnh gốc vẫn mờ:
- Dùng `-s 854x480` (tối thiểu) — không xuống dưới 360p
- Hoặc dùng **YouTube thumbnail API** cho ảnh tĩnh chất lượng cao:
  ```bash
  curl -sL -o thumb.jpg "https://img.youtube.com/vi/VIDEO_ID/maxresdefault.jpg"
  # 1920x1080, sắc nét
  ```
- Thêm `-q:v 2` (cao nhất) khi extract frame
