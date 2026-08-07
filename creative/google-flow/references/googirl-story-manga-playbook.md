# Viết kịch bản story-manga theo công thức Googirl (kiểm chứng 2026-08)

User nghiên cứu kênh Nhật **Googirl @googirl_manga** (123K subs, 134M views, 1.6 video/ngày — ngách "story manga recap" trùng 90% format video user làm: AI manga panel + TTS + Ken Burns). Công thức dưới đây đã áp dụng thành công: video test **"Con Dâu Bị Khinh Thường Hóa Ra Là CEO"** (40 panel, 7:18, folder `C:\Users\BAO\googirl-test\`).

## Công thức "scat" (スカッと — giải tỏa tức giận)
**Nạn nhân (thường là nữ) → bị khinh thường/ức hiếp → lật kèo ngoạn mục → kết có hậu.**
Chủ đề ăn khách: ngoại tình/phản bội, mẹ chồng/mẹ kế, chồng lười/vũ phu, bạn bè khinh người, con cái/làm mẹ. Cấu trúc video test đã chạy: mở đầu mẹ chồng sai vặt → chồng ngoại tình → ly hôn không tranh chấp → lộ thân phận CEO → nhà chồng phá sản quỳ xin → bị từ chối → hạnh phúc mới → bài học + disclaimer.

## Title hook
`【漫画】 + Câu nói TRỰC TIẾP của kẻ xấu + Kết quả gây tò mò` — ví dụ VN: `【Truyện tranh】"Mày nghĩ mày là ai?" — Cô gái bị coi thường bật lại cả nhà chồng【Phần 1】`

## Chiến thuật chia phần
- 前編/中編/後編 (phần 1/2/3) — cắt truyện dài 2–3 video; 2本立て = 2 truyện cùng chủ đề 1 video
- Độ dài chuẩn ngách: **10–25 phút/phần** (trung bình ~17 phút) — video 6-8 phút hơi ngắn
- Đăng 1 video/ngày; thêm disclaimer "câu chuyện là hư cấu"

## Khi viết kịch bản 40 panel cho pipeline này
- Giữ nhân vật nhất quán xuyên 40 prompt: mô tả ngắn lặp lại trong MỌI prompt (vd `a beautiful Vietnamese woman in her early thirties with gentle kind face, long black hair in a low bun, simple beige dress`).
- Đánh dấu bước ngoặt "lật kèo" bằng đổi trang phục nhân vật chính (áo be → vest trắng CEO).
- Giọng vi-VN-NamMinhNeural (rate -8%, pitch -10Hz) kể chuyện; nhạc piano cảm xúc cho drama gia đình (`no copyright emotional piano cinematic background` — kênh MorningLightMusic/BlueWhaleMusic đã dùng OK).
- Đầy đủ quy trình parse → Flow batch → TTS → render: xem `multi-panel-render-pipeline.md` cùng thư mục.

## Nghiên cứu kênh kiểu mẫu
Số liệu + kỹ thuật lấy data (InnerTube API, socialcounts.org, yt-dlp playlist uploads) — user sở hữu skill `youtube-niche-research` (không chỉnh được); nếu cần dữ liệu chi tiết kênh Googirl, xem file nghiên cứu tại `C:\Users\BAO\.hermes\googirl_manga_research.md`.
