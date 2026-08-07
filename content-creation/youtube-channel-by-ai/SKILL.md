---
name: youtube-channel-by-ai
description: "Quy trình xây kênh YouTube bằng AI (theo Quốc Anh - 10X OS 2026): tìm ngách 'con cá lớn trong ao bé' → phân tích kênh đối thủ qua chỉ số + bình luận (G.A.P) → viết tiêu đề/thumbnail/kịch bản → hệ thống hóa thành skill/prompt. Dùng khi user muốn chọn ngách mới, phân tích đối thủ, hoặc lên kế hoạch kênh YouTube có hệ thống."
---

# Xây Kênh YouTube Bằng AI — Quy Trình (theo 10X OS 2026)

## Khi nào dùng
- User muốn chọn ngách mới / kiểm chứng ngách đang làm
- User gửi link kênh/video đối thủ muốn "học theo" hoặc "review"
- Cần lên kế hoạch kênh có hệ thống thay vì làm tự phát
- Kết hợp tốt với skill `youtube-channel-planning`, `youtube-niche-research`

## Nguyên tắc cốt lõi
1. **Copy kênh thành công = dễ. Phân tích ra quy trình = khó = giá trị.**
2. **Con cá lớn trong ao bé** — đào sâu ngách: AI → AI edit video → AI Shorts → AI Shorts TikTok
3. Ngách phải = thị trường cần + hợp thế mạnh bản thân (đam mê)
4. Bình luận đối thủ = mỏ vàng ít ai khai thác (khách nói hết mọi nhu cầu)

## Bước 1 — Tìm ngách (Niche)

### Đào sâu (funnel)
```
Chủ đề lớn (AI)
 └─ AI edit video
     └─ AI edit Shorts
         └─ AI Shorts cho TikTok  ← nhỏ, đủ tìm kiếm, dễ chiếm lĩnh
```
- Mỗi cấp đào sâu = ít đối thủ hơn, dễ lên top hơn
- Ngách phải có **đủ lượng tìm kiếm** (kiểm chứng bằng Google Trends)

### Ngách CẤM (dính = mất 2 năm làm lại)
- Chính trị, tin giả, drama gia đình, bạo lực
- Bất kỳ ngách vi phạm chính sách YouTube / gây tranh cãi độc hại

### Kiểm chứng ngách (không xin ai)
1. **Google Trends** — xu hướng tìm kiếm ổn định/tăng?
2. **View đối thủ** — video top có view cao đều (nhu cầu thật)?
3. **Bình luận** — chất lượng tương tác (xem Bước 2)

## Bước 2 — Phân tích kênh đối thủ (G.A.P method)

### Chỉ số cốt lõi cần hiểu
| Chỉ số | Ý nghĩa | Công cụ |
|:-------|:--------|:--------|
| View | Nhu cầu thật của thị trường | yt-dlp --print view_count |
| CTR | Tiêu đề + thumbnail có hút không | YouTube Studio |
| Retention | Nội dung giữ chân không | YouTube Studio |
| Comment | Mức độ gắn kết + **khoảng trống nội dung** | AI đọc batch |

### G.A.P — tìm khoảng trống từ bình luận
**Cách làm (mỏ vàng):**
1. Lấy toàn bộ bình luận video đối thủ (yt-dlp --write-comments hoặc API)
2. Nhờ AI thống kê: *"Đâu là những câu hỏi khán giả mong muốn được xem từ video này mà chưa được trả lời?"*
3. Tổng hợp → danh sách chủ đề video tiềm năng CHƯA ai làm
4. Tín hiệu mạnh: comment "chia sẻ thêm về X đi", "làm video về Y không?"

**Ví dụ ông anh dùng:** vào quán phở đối thủ không hỏi được thực khách, nhưng bình luận YouTube = thực khách nói hết.

### Quy trình thực thi (đã test 2026-08-01)
```bash
# 1. Lấy transcript đối thủ (lấy ý tưởng cấu trúc)
yt-dlp --skip-download --write-auto-subs --sub-langs vi --sub-format vtt -o chan.%(ext)s "URL"

# 2. Lấy bình luận — BẮT BUỘC --write-info-json (chính command này đã chạy OK):
yt-dlp --skip-download --write-comments --write-info-json --no-progress -o "qa_%(id)s" "URL"
```
⚠️ **Pitfall (đã dính):** `--write-comments` MÀ KHÔNG có `--write-info-json` → yt-dlp chỉ in "Extracted N comments" rồi KHÔNG ghi file nào. Comment chỉ được lưu TRONG info.json (key `comments`). Parse:
```python
import json
data = json.load(open("qa_UXID.info.json"))
for i, c in enumerate(data.get("comments", []), 1):
    print(f"{i}. {c.get('text','').replace(chr(10),' ')}")
# Ghi chú: comment lấy được là top-level (không gồm replies); giới hạn ~30/đợt
```

```bash
# 3. Dán transcript/comments vào LLM với prompt G.A.P
#    Prompt: "Đâu là những câu hỏi khán giả mong muốn được xem từ video này mà chưa được trả lời?"
```

**Kết quả thực tế (2026-08-01, video 10X OS 73 phút, 30 comments):** 10 chủ đề G.A.P tìm được — nổi bật: *"xây kênh bằng AI FREE thay Claude đắt"* (comment: "bao nhiêu tiền token cho đủ"), *"hướng dẫn dùng Notion"*, *"fix lỗi mất tiếng khi render"* (4 người báo cùng 1 lỗi 49:54 — tín hiệu mạnh). Insight: khán giả kênh dạy làm YouTube VN = người mới, ít tiền, muốn thực hành rẻ + chi tiết từng bước.

**Từ G.A.P → video (đã làm):** user chọn topic #9 "Xây kênh chỉ bằng điện thoại" → script cartoon 12 cảnh (707 từ ≈ 1:30 với giọng hài +30%) → render bằng `cartoon-storytelling-video` pipeline → 3.3MB. Luồng hoàn chỉnh: G.A.P topics → user chọn 1 → script theo cấu trúc (hook → bước số → kết + CTA) → pipeline cartoon/news → upload uguu. Chủ đề G.A.P tự nhiên khớp pipeline $0 (AI free, CapCut, Canva).

## Bước 3 — Sản xuất (tiêu đề → thumbnail → kịch bản)

### Tiêu đề
- Gây tò mò, có số, có lợi ích: "6 Lời Khuyên Khi Nhận Lương", "Hầu Hết Mọi Người Đều LÀM SAI!"
- Viết 5-10 biến thể → chọn 3 tốt nhất → A/B test bằng CTR

### Thumbnail
- Tương phản cao, chữ to tối đa 3 từ, mặt người/biểu cảm
- Có thể dùng FLUX (chỉ khi user duyệt) hoặc Cairo vector

### Kịch bản (cấu trúc đã chứng minh)
```
Hook (0-30s) → Bối cảnh → Nội dung chính (đánh số) → Kết + CTA
```
- Tham khảo skill `youtube-video-review` (13 segments) và `anh-ba-tai-chinh-style` (8 phần)

## Bước 4 — Hệ thống hóa
- Mỗi lần làm xong 1 video → đúc kết: prompt dùng được, skill, template script
- Mục tiêu: 1 giờ/kênh chuyên gia, từ phân tích → xuất bản
- Tái sử dụng pipeline có sẵn: `cartoon-storytelling-video`, `vox-story-free`, `web-to-video-news`, `youtube-video-review`

## Checklist kênh mới
- [ ] Chọn ngách đào sâu (con cá lớn trong ao bé)
- [ ] Kiểm chứng: Google Trends + view đối thủ + comment
- [ ] G.A.P: AI thống kê comment đối thủ → 10 chủ đề chưa ai làm
- [ ] Chọn 3 chủ đề đầu tiên (ưu tiên G.A.P)
- [ ] Viết tiêu đề 5-10 biến thể
- [ ] Làm thumbnail theo chuẩn
- [ ] Sản xuất video bằng pipeline có sẵn
- [ ] Đăng + theo dõi CTR/retention 48h

## Chi phí: $0 (AI local + yt-dlp + edge-tts)
