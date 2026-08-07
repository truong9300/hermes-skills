---
name: web-to-video-news
description: "Pipeline chuyển tin tức từ web thành video tiếng Việt — đọc bài báo → tóm tắt → edge-tts Nam Minh → Pexels/stock frame → upload. 100% $0."
---

# web-to-video-news — Web Article → Video News

## Quy tắc vàng
- **KHÔNG copy nguyên văn** — viết lại script riêng, tóm tắt ý chính
- **KHÔNG dùng FLUX** — Pexels / stock video frames
- **Giọng Nam Minh** tiếng Việt
- **Duration 1-2 phút** — script ~250-350 từ
- **Luôn có logo hổ** góc trên-phải

## ⭐ Nâng cấp: Word-level highlight (ưu tiên dùng — 2026-07-31)

Thay vì karaoke câu-level (vox-story align), dùng **faster-whisper word_timestamps** → chữ sáng **từng từ** theo giọng đọc (kiểu TikTok/Shorts, timing ~98%). Chi tiết đầy đủ ở skill `karaoke-video-timing` (mục Voiceover/TTS).

```python
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, _ = model.transcribe("voice.wav", language="vi",
    word_timestamps=True, vad_filter=False)  # vad_filter=False BẮT BUỘC
words = [{"word": w.word, "start": w.start, "end": w.end}
         for seg in segments for w in (seg.words or [])]
```

Rồi build ASS word-level (font 40, wrap ≤30 ký tự/hàng — tránh tràn màn hình), nền là **card digest bản tin gốc** (PIL tái tạo: header xanh #1877f2 + từng tin card trắng #f7f9fc) hoặc Pexels.

**KHÔNG dùng WhisperX cho TTS** — VAD của nó lọc cả giọng đọc sạch (43s chỉ bắt 31 từ). faster-whisper bắt đủ 121 từ.

### Build ASS word-level — 3 pitfall đã dính (2026-07-31)

1. **Màu ASS là BGR, không phải RGB!** `&H00E8A33D` sẽ hiện **xanh dương** chứ không phải vàng gold. Vàng #E8A33D phải viết ngược: `&H003DA3E8` (format `&HAABBGGRR`). Kiểm tra bằng vision_analyze frame sau render — màu sai là dấu hiệu đầu tiên.

2. **Chia từ theo INDEX, không theo chuỗi.** `if w in row` (match nội dung) → từ trùng ("AI", "và", "của") xuất hiện ở MỌI row → giây 16 hiện 3 dòng cùng nội dung. Phải chia index liên tiếp: `split_indices()` cắt danh sách từ thành các đoạn theo độ dài ký tự, mỗi row nhận đúng các index của nó.

3. **Ép không chồng thời gian + 1 dòng tại 1 thời điểm.** Mỗi Dialogue phải có start/end riêng (từ đầu row → cuối row), và `if row_start < prev_row_end: row_start = prev_row_end` — nếu không, các row của cùng câu hiện đồng loạt. Verify: `grep '^Dialogue' subs.ass | awk` đếm overlap phải = 0. Dòng dài >30 ký tự bị libass wrap thành 2 dòng vật lý → giảm MAX_CHARS xuống ~22.

4. **Vị trí chữ cố định phía đáy** (user yêu cầu "chữ chạy vị trí dòng cố định phía đáy màn hình"): `y = H - 100 - (nrows-1)*(FONT+8) + ri*(FONT+8)` thay vì giữa màn hình.

## Quy trình

### 1. Đọc bài báo
Dùng `web_extract` tool lấy nội dung, tóm tắt ý chính.

### 2. Viết script tiếng Việt
Hook → Bối cảnh → 3-5 ý chính → Phân tích → Kết luận → Disclaimer

### 3. Segment + Voice
```bash
cd /root/vox-story
mkdir -p projects/<slug>/{audio,images,data,clips,out}
cp config.json projects/<slug>/
python3.11 run.py segment --slug <slug>
source /root/voxenv/bin/activate
edge-tts --voice vi-VN-NamMinhNeural --file projects/<slug>/script.txt --write-media projects/<slug>/audio/voice.wav
```

### 4. Ảnh nền (KHÔNG dùng ảnh chung chung, KHÔNG để màn hình đen)

Mỗi scene phải có visual liên quan nội dung:

| Nội dung | Visual |
|----------|--------|
| Quốc gia | 🏳️ **Cờ / màu đại diện + text** (PIL) |
| Số liệu, so sánh | 📊 **Chart bar bắt buộc** |
| Kinh tế, thị trường | Stock video frames (Pexels) |
| Cảnh báo, kết luận | Nền màu + text trắng |

**Không có ảnh phù hợp?** Dùng PIL tạo background:

```python
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGB", (640,360), (218,37,29))
draw = ImageDraw.Draw(img)
font = ImageFont.truetype("DejaVuSans.ttf", 50)
text = "VIET NAM"
bbox = draw.textbbox((0,0), text, font=font)
draw.text(((640-bbox[2])//2, (360-bbox[3])//2), text, fill=(255,255,255), font=font)
img.save("images/bg_01.jpg", quality=85)
```

Pexels URLs mẫu (tech/stock):
```bash
curl -sL -o images/seg_XX.jpg "https://images.pexels.com/photos/4386330/pexels-photo-4386330.jpeg?cs=srgb&dl=pexels-photo-4386330.jpeg&w=640"
```

### 5. Setup manifest (timing)
```python
import json
m=json.load(open("/root/vox-story/projects/<slug>/manifest.json"))
total_w=sum(s["words"] for s in m["segments"])
wps=total_w/DURATION
cur=0.0
for s in m["segments"]:
    dur=s["words"]/wps
    s["start"]=round(cur,3); s["end"]=round(cur+dur,3)
    s["duration"]=round(dur,3); cur+=dur
for s in m["segments"]:
    s["image"]=f"seg_{s['idx']:02d}.jpg"; s["chart"]=None
json.dump(m,open("manifest.json","w"),indent=2)
```

### 6. Chart (nếu có số liệu)
```python
chart = {"type": "bar", "data": "data/file.csv", "name": "col1", "value": "col2", "title": "...", "value_format": "{:,.0f}"}
```

### 7. Align tieng Viet + Karaoke (neu can)
Khi can phu de karaoke cho tin tieng Viet, config align:
```python
cfg = json.load(open("config.json"))
cfg["align"]["language"] = "vi"
```

Chay align + karaoke:
```bash
cd /root/vox-story
python3.11 run.py align --slug <slug>
python3.11 run.py karaoke --slug <slug>
rm -f projects/<slug>/out/subs.srt  # BAT BUOC
```

Dung `ass=` filter (khong dung `subtitles=`):
```bash
-filter_complex "[v]ass=out/subs.ass[vout]"
```

### 8. Render + Logo
```bash
cd /root/vox-story
rm -f projects/<slug>/clips/*.mp4 projects/<slug>/out/final.mp4
python3.11 run.py render --slug <slug>
# Nếu final pass lỗi (dừng ở "clips concatenated"):
source /root/voxenv/bin/activate
ffmpeg -y -i projects/<slug>/out/video_silent.mp4 \
  -i projects/<slug>/audio/voice.wav \
  -i /root/vox-story/projects/tiger/images/tiger_cutout_2x.png \
  -filter_complex "[0:v][2:v]overlay=W-w-25:25:enable='between(t,0,999)'[vout]" \
  -map "[vout]" -map 1:a \
  -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest -movflags +faststart \
  projects/<slug>/out/<slug>_final.mp4
```

### 9. Upload
```bash
curl -s -F 'files[]=@...' https://uguu.se/upload
# Fallback: curl -s -F 'file=@...' https://tmpfiles.org/api/v1/upload
```

## ⚠️ Những lỗi dễ mắc

| Lỗi | Fix |
|-----|:---:|
| **Render báo "Missing images for segments [1..N] — run images first"** | Copy file ảnh vào images/ thôi KHÔNG đủ — manifest.json phải có field `image` trên MỖI segment: `s["image"] = "images/seg_XX.jpg"` (kèm prefix `images/`). Xem bước 5. |
| **PIL text bị lỗi font tiếng Việt** | Dùng DejaVu Sans + viết script .py local rồi scp (bash inline hỏng encoding) |
| **Text tràn màn hình 640x360** | Word-wrap tại 600px, font 28-36. Dùng `draw.textbbox()` để đo |
| **Download Pexels bị 27 byte (HTML)** | Thay URL khác hoặc dùng PIL tạo background. Kiểm tra: `file seg_XX.jpg` |
| **Quên xoá SRT** | `rm -f out/subs.srt` trước render nếu dùng ASS karaoke |
| **Final pass timeout** | Làm thủ công ffmpeg ghép audio + logo |
| **Chart render quá chậm (VPS 1 core)** | ~0.2x realtime. Mỗi chart ~1 phút. Dùng timeout 120s+ |

## ⚠️ Chủ đề nhạy cảm chính trị (bài học 2026-08-01 — White House lab-leak)

Khi user gửi link tin nhạy cảm (chính trị, dịch bệnh, tranh cãi quốc tế):
1. **Hỏi user chọn style** — news nghiêm túc (`--rate=-5%`, KHÔNG giọng hài) vs cartoon nghiêm túc vs video dài. Đừng tự chọn giọng hài cho chủ đề nghiêm trọng.
2. **Disclaimer bắt buộc ở CUỐI video**, nêu rõ nguồn + góc nhìn: *"Đây là báo cáo của [cơ quan], công bố trên [trang], phản ánh quan điểm chính trị của [phía]. Kết luận vẫn gây tranh cãi giữa các nhà khoa học. Video chỉ nhằm mục đích thông tin."*
3. **Ưu tiên ảnh chính thức từ chính trang nguồn** — URL `wp-content/uploads/` của whitehouse.gov tải trực tiếp được, chất lượng cao (không cần Pexels). Resize 854x480 crop-center trước khi dùng.
4. Viết script trung lập: dùng "theo đánh giá của tiểu ban / báo cáo cáo buộc" thay vì khẳng định sự thật tuyệt đối.

## Lưu ý
- Kiểm tra disk VPS: `df -h /` (cần <90%)
- Nếu video <90s → không cần karaoke
- Nếu cần karaoke: chạy align + karaoke + thêm `ass=out/subs.ass` vào filter
