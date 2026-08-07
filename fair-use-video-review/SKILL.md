---
name: fair-use-video-review
description: Hướng dẫn cắt video review hợp lệ (fair use) cho YouTube - tránh copyright strike
category: content-creation
---

# 📋 Fair Use Video Review - Hướng dẫn cắt hợp lệ

## Pipeline review (cụ thể)

### Step 1 — Lấy thông tin video
```bash
yt-dlp --print "%(title)s\n%(channel)s\n%(duration)s\n%(view_count)s\n%(description)s" "URL"
```

### Step 2 — Tải 1 đoạn ngắn (tối đa 15s)
```bash
yt-dlp -f 'worstvideo[height<=360]+worstaudio/worst' -o "clip.mp4" \
  --download-sections "*0:30-0:45" \
  --force-keyframes-at-cut "URL"
```

### Step 3 — Extract frame + vision analyze
```bash
ffmpeg -y -i clip.mp4 -vf "fps=1" frame_%d.jpg
```
Then inspect with `vision_analyze`.

### Step 4 — Viết review, gen voice
```bash
python3 -c "
import asyncio, edge_tts
async def main():
    t = 'Nhan xet cua ban o day...'
    await edge_tts.Communicate(t, 'en-US-JennyNeural', rate='-5%').save('review.ogg')
asyncio.run(main())
"
```

### Step 5 — Ghép clip + voice thành short
```bash
FONT='/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf'
ffmpeg -y -i clip.mp4 -i review.ogg \
  -filter_complex "\
    [0:v]scale=1080:1920:force_original_aspect_ratio=decrease,\
    pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,\
    drawtext=text=REVIEW:fontfile=${FONT}:fontcolor=yellow:fontsize=20:x=w-text_w-10:y=10:box=1:boxcolor=black@0.5,\
    drawtext=text=Nguon:channelname:fontfile=${FONT}:fontcolor=white:fontsize=14:x=10:y=h-30:box=1:boxcolor=black@0.5[v]" \
  -map '[v]' -map '1:a' \
  -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest review_short.mp4
```

## Nguyên tắc vàng

1. **Mục đích:** Phải có **bình luận / review / phân tích** của anh
2. **Tỷ lệ:** Cắt **dưới 15s** mỗi đoạn gốc
3. **Tổng:** Đoạn gốc không quá **20%** video của anh
4. **Chất lượng:** Phải **thay đổi** (thêm voice, zoom, text) — không reup nguyên bản

## Công thức 15-15-15

```
[15s] ⏪ Clip gốc (có ghi nguồn góc phải)
[15s] 🗣️ Giọng anh review: "Điểm hay là..."
[15s] ⏪ Clip gốc tiếp theo
[15s] 🗣️ Giọng anh phân tích
```

## Tỷ lệ an toàn

| Đoạn gốc | Video anh | Kết luận |
|:---------:|:---------:|:---------|
| < 10% | 10 phút | ✅ **Cực kỳ an toàn** |
| 10-20% | 10 phút | ✅ **An toàn** |
| 20-30% | 10 phút | ⚠️ **Rủi ro** |
| > 30% | 10 phút | ❌ **Nguy hiểm** |

## Cách ghi nguồn

Thêm text overlay góc phải video:
```
📺 Nguồn: @channel_name
```
hoặc trong description:
```
Video tham khảo: https://youtube.com/watch?v=...
```

## Kỹ thuật cắt bằng ffmpeg

### Cắt 1 đoạn 10s từ video:
```bash
ffmpeg -i video.mp4 -ss 00:05:00 -t 10 -c copy clip_10s.mp4
```

### Thêm text nguồn + làm mờ nhẹ:
```bash
ffmpeg -i clip_10s.mp4 \
  -vf "drawtext=text='Nguồn: @channel':fontcolor=white:fontsize=20:x=w-text_w-10:y=10:box=1:boxcolor=black@0.5" \
  clip_final.mp4
```

### Ghép clip gốc + voice review:
```bash
ffmpeg -i clip_10s.mp4 -i voice_review.ogg \
  -c:v copy -c:a aac -shortest output.mp4
```

## Biến thể: Review phim

### Trailer vs phim gốc

| Nguồn | An toàn? | Lý do |
|:-----|:--------:|:------|
| 🎬 **Trailer chính thức** | ✅ **An toàn tuyệt đối** | Nhà phát hành muốn lan truyền |
| 🎥 **Clip từ phim gốc** | ⚠️ Có rủi ro | Dễ bị Content ID claim |
| 📸 **Poster/ảnh quảng bá** | ✅ An toàn | Fair use image review |

### Pipeline review phim (trailer-only)
```bash
# 1. Tải trailer
yt-dlp -f 'worstvideo[height<=360]+worstaudio/worst' -o "trailer.mp4" \
  --download-sections "*0:00-0:15" "TRAILER_URL"

# 2. Phân tích: vision_analyze + web research (plot, acting, cinematography)
# 3. Gen voice review (30-60s)
edge-tts ... en-US-JennyNeural ... review_phim.ogg

# 4. Ghép: trailer clip (15s) + voice review + rating
ffmpeg -i trailer.mp4 -i review_phim.ogg -filter_complex "
  [0:v]scale=1080:1920:force_original_aspect_ratio=decrease,
   pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,
   drawtext=text='🎬 REVIEW PHIM':fontcolor=yellow:fontsize=24:x=w-text_w-10:y=10,
   drawtext=text='Nguồn: Trailer chính thức':fontcolor=white:fontsize=14:x=10:y=h-30[v]
" -map '[v]' -map '1:a' -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest review_phim.mp4
```

### Nội dung (không cần xem cả phim)
- ✅ Trailer visuals (màu sắc, góc quay, hiệu ứng)
- ✅ Plot summary (Wikipedia, IMDb, Rotten Tomatoes)
- ✅ Diễn xuất (trailer + review báo chí)
- ✅ Rating công chúng
- ❌ Spoiler chi tiết

## Hạn chế: Đọc bình luận

yt-dlp không hỗ trợ đọc comments ổn định.
Cách thay thế:
1. **Browser tool** (cần GUI desktop — Windows OpenClaw)
2. **YouTube API** (cần API key + OAuth)
3. **youtube-comment-downloader** (pip — không ổn định trên Termux)

## Các kênh làm đúng

| Kênh | Nội dung | Cách làm |
|:-----|:---------|:---------|
| Wavy | Review anime | 5-10s clip + voice review |
| Mista GG | Review drama | 10s clip + phân tích |
| Penguinz0 | Review game | 15s clip + commentary |

## Checklist trước khi đăng

- [ ] Đoạn gốc < 15s mỗi cái?
- [ ] Tổng clip gốc < 20% video?
- [ ] Có voice review/phân tích?
- [ ] Có ghi nguồn?
- [ ] Đã thay đổi (zoom/text/effect)?
- [ ] Mục đích rõ ràng (review/giáo dục)?

## Lưu ý
- YouTube **Content ID** tự động quét — nếu bị strike thì dispute với lý do fair use
- Nhật Bản thường **strict hơn** Mỹ/Úc về bản quyền
- Kênh Nhật thường ít claim nếu chỉ dùng <10s
