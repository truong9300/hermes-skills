# ass= vs subtitles= filter — Critical Finding

## Vấn đề

Khi dùng `subtitles=` filter của ffmpeg với ASS file có karaoke `\k` tags, 
**karaoke highlighting không hoạt động**. Chữ hiện ra nhưng không có hiệu ứng 
tô màu theo thời gian.

## Nguyên nhân

| Filter | Hành vi | Karaoke `\k` tags |
|--------|---------|:------------------:|
| `subtitles=file.ass` | Đọc ASS qua libass nhưng chỉ render frame cuối | ❌ Không |
| `ass=file.ass` | Render ASS trực tiếp qua libass native | ✅ Có |

`subtitles=` filter được thiết kế cho các định dạng subtitle thông thường (SRT, 
SSA basic). Nó không xử lý đúng các timing `\k` karaoke trong ASS.

`ass=` filter là phiên bản chuyên dụng cho ASS/SSA, hỗ trợ đầy đủ karaoke.

## Fix

```bash
# SAI - karaoke không chạy:
ffmpeg -i video.mp4 -vf "subtitles=subs.ass" ...

# ĐÚNG - karaoke hoạt động:
ffmpeg -i video.mp4 -vf "ass=subs.ass" ...

# ĐÚNG - trong filter_complex:
ffmpeg -i video.mp4 -i logo.png \
  -filter_complex "[0:v][1:v]overlay=0:0[vt];[vt]ass=subs.ass[vout]" \
  ...
```

## Kiểm tra

Sau khi render, kiểm tra chữ có đổi màu theo giọng đọc không. 
Nếu tất cả chữ đều trắng (hoặc vàng) từ đầu đến cuối → đang dùng 
`subtitles=` thay vì `ass=`.
