---
name: youtube-channel-intel
description: "Nghiên cứu 1 kênh YouTube: resolve handle, stats, format."
---

# YouTube Channel Intel — điều tra 1 kênh cụ thể

Use khi user đưa tên/handle 1 kênh và muốn biết: kênh đó là gì, bao nhiêu sub/view, kiếm bao nhiêu, format ra sao, học được gì. Là bước nhanh (5-10 phút) trước khi quyết định làm theo/bắt chước format.

## Workflow

### 1. Resolve handle (chịu được typo — user thường gõ sai)
- Thử `https://www.youtube.com/@<handle>` — 404 ≠ kênh không tồn tại (vd "googirl_maga" → thật là `@googirl_manga`, 2026-08).
- Resolve bằng **InnerTube search API + channel-only filter** (chạy không cần browser/cookie):
  ```bash
  curl -s "https://www.youtube.com/youtubei/v1/search?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8" \
    -H "Content-Type: application/json" \
    -d '{"context":{"client":{"clientName":"WEB","clientVersion":"2.20240726.01.00"}},"query":"<tên mờ>","params":"EgIQAg%3D%3D"}'
  ```
  Parse `channelRenderer` (regex `"channelId":"(UC[^"]+)"` gần `"simpleText":"<tên kênh>"`) → channelId. Đối chiếu tên gần đúng (khác ngôn ngữ: kênh Nhật tên viết bằng katakana + `【公式...】`).
- **yt-dlp `-j <channel_url>` bị bot-block** (timeout ~120s) — đừng phụ thuộc.

### 2. Lấy stats bằng channelId (nguồn chính: analytics sites)
- **socialcounts.org**: `https://socialcounts.org/youtube-live-subscriber-count/<UC...>` — kiểm chứng 2026-08: trả bảng đầy đủ subs/views/videos từng ngày (~2 tuần) + est. revenue/ngày, hoạt động cả kênh nhỏ. Ưu tiên dùng.
- Cross-check: socialblade.com `/youtube/channel/<UC...>` (subs, views, videos, created date, grade, rank).
- YouTube channel page trực tiếp bị 403 với user chưa đăng nhập — đừng mất thời gian.

### 3. Nội dung kênh + format
- Mô tả kênh: từ search response (`descriptionSnippet`) hoặc browse API (`channelMetadataRenderer`) — tiếng Nhật/Trung thì dịch ý chính (thể loại truyện, disclaimer).
- Video gần nhất: browse API tab videos parse KÉM (chỉ lấy được video mới nhất + views) — đủ để biết chủ đề + mức views trung bình; đừng cố lấy top videos qua API này.
- Đánh giá format theo mô tả + tên video (công thức kể chuyện, độ dài, tần suất đăng).

### 4. Báo cáo (tiếng Việt, bảng)
Bảng: Subs | Tổng views | Videos | Tạo kênh | Views/ngày | View:Sub ratio | Est. earnings/ngày | Rank | Grade.
Kèm: mô tả kênh (dịch), đặc điểm format, **bài học áp dụng** cho kênh user (công thức thắng, tần suất, rủi ro policy, khác biệt CPM), verdict ngắn.

## Pitfalls
- Handle typo → luôn InnerTube search trước khi kết luận "không có kênh".
- View:Sub ratio cao (>100:1) = xem nhiều ít sub (đề xuất/search-driven) — tín hiệu nhu cầu, không phải sub mua.
- Kênh nước ngoài: chú ý CPM thấp (JP manga ~$0.3-1 RPM) — đừng nhân thẳng est. earnings ra doanh thu của bản nhái ở thị trường khác.
- Phân biệt kênh official (manga tự vẽ, "公式") vs AI recap ăn cắp — rủi ro policy hoàn toàn khác.
- Báo cáo lưu về `~/.hermes/<kênh>_research.md` để dùng lại.

## References
- `references/googirl-manga-worked-example.md` — ví dụ hoàn chỉnh: handle sai → resolve → stats → phân tích format kênh manga kể chuyện Nhật 123K subs.
- Workflow đầy đủ cho CẢ NGÁCH (không chỉ 1 kênh): skill `youtube-niche-research` (user-owned — nếu cần sửa phải `hermes curator adopt`).
