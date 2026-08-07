# YouTube AI Pipeline 2026 — Full Production Workflow
*Based on: Thanh Hải Learn AI video + Google Doc guide*

## Bước 1: Tìm chủ đề & nghiên cứu thị trường
- Chọn ngách yêu thích / có hiểu biết
- Tìm kênh nhiều view, ít sub (<100K)
- Like/Subscribe để YouTube gợi ý thêm
- **Tiêu chí:** Phù hợp thời gian, tài chính, duy trì lâu dài

## Bước 2: Tìm Format Win
> **Copy format từ ngách A → áp dụng sang ngách B**
- Tìm format đã thành công trong lĩnh vực khác
- Biến tấu cách trình bày (hook, nhịp dựng, kể chuyện...)
- Dùng Claude/DeepSeek gợi ý ý tưởng
- Search YouTube xem có ai đã làm format đó chưa

## Bước 3: Phân tích kịch bản Viral
- Thu thập 10 kịch bản/video viral từ đối thủ
- **Phân tích:** Hook, bố cục, cách kể chuyện, nhịp nội dung, CTA
- **Tổng hợp** thành framework chiến thắng
- **Tạo prompt** viết kịch bản theo framework — chỉ cần nhập tiêu đề
- Phân tích style ảnh → lấy prompt tạo ảnh cố định

## Bước 4: Tạo Voice & SRT
- **Edge TTS** (free): `en-AU-NatashaNeural` (Úc), `vi-VN-NamMinhNeural` (VN), `en-US-JennyNeural` (Mỹ)
- Tạo SRT từ voice: CapCut hoặc Whisper (đã cài trên VPS)
- **Prompt chỉnh SRT:** Gộp câu vụn → block 5-8s, đánh số thứ tự
- **Prompt tạo image prompt từ SRT:** 1 block SRT = 1 prompt ảnh, giữ nguyên số thứ tự

## Bước 5: Tạo hình ảnh & video
- **FLUX** (qua Nous): $0.015/ảnh
- **DeepInfra SDXL Turbo**: $0.0002/ảnh (rẻ nhất cho bulk)
- **Pixverse V6** (image-to-video): $0.025/video 5s
- Dùng prompt đã chuẩn bị từ Bước 4

## Bước 6: Edit video
- **Pipeline tự động:** Cairo + ffmpeg (đã có trên VPS)
- **Hoặc CapCut:** Kéo ảnh/video + audio + SRT → edit → xuất

## Bước 7: Đăng video & SEO
- Dùng SRT để AI viết: **tiêu đề**, **mô tả**, **hashtag**, **từ khóa**
- **Thumbnail:** Phân tích thumbnail đối thủ + AI tạo tối ưu
- Điền đầy đủ tất cả mục YouTube cho phép

## Test & Đánh giá
| Kết quả | Hành động |
|---------|----------|
| Không impressions | Thêm 10 video nữa |
| 20 video vẫn không impressions | **Sai chủ đề → quay lại Bước 1** |
| Có impressions, CTR thấp | Tối ưu thumbnail + tiêu đề |
| CTR tốt, watch time thấp | Tối ưu hook + nhịp dựng |
| Mọi chỉ số ổn, view thấp | Tiếp tục đăng đều |

## Công cụ hiện có (Hermes Agent)
- ✅ Edge-TTS (free) — Nam Minh, Natasha, Jenny
- ✅ Cairo + ffmpeg — Render video $0
- ✅ Whisper — Word-level timing
- ✅ FLUX (qua Nous) — $0.015/ảnh
- ✅ Pixverse (qua Nous) — $0.025/video 5s
- ✅ DeepSeek — $19.03 balance

*Nguồn: Thanh Hải Learn AI — https://youtube.com/watch?v=WI29qBvzUXI*
