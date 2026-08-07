# Ví dụ hoàn chỉnh: Googirl 【公式漫画チャンネル】(@googirl_manga) — 2026-08-07

## Tình huống
User: "Nghiên cứu Kênh googirl_maga". Web search trả toàn kênh sai (Googirl Dance, GOOD Magazine...) — handle trực tiếp `youtube.com/@googirl_maga` → **404**. Kênh thật: **@googirl_manga** (manga, không phải maga) — kênh Nhật "manga kể chuyện" 123K subs.

## Cách resolve (2 bước)
1. InnerTube search với params channel-only `EgIQAg%3D%3D` → response chứa `channelRenderer`:
   - channelId: `UCwKUH9NCJvPxO30r5wslqmw`
   - title: `Googirl 【公式漫画チャンネル】`
   - handle: `/@googirl_manga`
   - descriptionSnippet (dịch): "Video hóa manga do họa sĩ & biên kịch nổi tiếng thực hiện! Thể loại スカッと系 (giải tỏa) / 恋愛系 / 不倫系 / 義母系 / ママ友系... *hư cấu*"
2. Stats bằng channelId qua **socialcounts.org** `/youtube-live-subscriber-count/UCwKUH9NCJvPxO30r5wslqmw` (web_extract OK, trả bảng 2 tuần). Cross-check socialblade.

## Số liệu thu được
| Metric | Value |
|---|---|
| Subs | 123K (123,011) |
| Tổng views | 134.2M |
| Videos | 838 (~1.6/ngày) |
| Tạo kênh | 30/09/2024 (~1.8 năm) |
| Views/ngày | ~180K (đỉnh 597K, hôm thứ 2) |
| Subs/tuần | +1K |
| View:Sub | **1,091:1** |
| Est. earnings | $32–$509/ngày (SocialBlade) |
| Rank | #2,218 TG · #1,167 JP · Grade B- |

Video mới nhất (browse tab videos chỉ lấy được 1 cái): "ママ友達のマウント合戦" (mẹ bạn khoe nghề chồng) — **609K views**.

## Phân tích format + bài học
- Kênh **official (公式)** — manga TỰ vẽ, không phải AI recap ăn cắp → an toàn policy. Điểm khác biệt quan trọng với kênh AI vẽ panel gốc (vẫn an toàn vì panel gốc).
- Công thức thắng: story manga recap "scat" (giải tỏa): mâu thuẫn → leo thang → lật kèo → kết có hậu. Trùng 90% với kịch bản "Sát Thủ Số 1 Trùng Sinh" (phế vật → trùng sinh → lật kèo).
- View:Sub 1,091:1 → nhu cầu search/đề xuất khổng lồ, không cần sub nhiều.
- Cadence: 1-2 video/ngày.
- CPM Nhật manga thấp (~$0.3-1 RPM) → bản nhái VN/Mỹ lợi hơn.
- Disclaimer hư cấu trong mô tả — nên thêm.

## Kết luận quy trình
Web search không index nổi kênh nhỏ + handle typo → **InnerTube search là bước resolve bắt buộc** trước khi kết luận "không tồn tại". socialcounts.org = nguồn stats chính đáng tin (thay thế socialblade khi cần nhanh, không cần login).
