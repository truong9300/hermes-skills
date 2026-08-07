# ass= vs subtitles= filter — Critical Finding

## Vấn đề

`subtitles=` filter trong ffmpeg KHÔNG render karaoke `\k` tags từ ASS file.
Karaoke highlighting không hoạt động — text hiện ra nhưng không có hiệu ứng tô màu.

## Fix

```bash
# SAI - karaoke không chạy:
ffmpeg ... -vf "subtitles=out/subs.ass" ...

# ĐÚNG - karaoke hoạt động:
ffmpeg ... -vf "ass=out/subs.ass" ...

# Trong filter_complex:
ffmpeg ... -filter_complex "[0:v]ass=out/subs.ass[vout]" ...
```

## Nguyên nhân

| Filter | Cơ chế | Karaoke `\k` |
|--------|--------|:------------:|
| `subtitles=` | Đa năng (SRT/SSA/ASS) | ❌ |
| `ass=` | Chuyên ASS/SSA, xử lý native | ✅ |

## Kiểm tra

Sau render: nếu tất cả chữ đều trắng (hoặc vàng) từ đầu đến cuối → đang dùng `subtitles=`.
Nếu chữ chuyển từ trắng→vàng theo giọng → dùng đúng `ass=`.
