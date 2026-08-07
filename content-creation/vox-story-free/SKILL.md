---
name: vox-story-free
description: "Pipeline làm video kể chuyện bằng ảnh tĩnh + biểu đồ động + cutout — free 100%. edge-tts thay ElevenLabs, matplotlib chart, Pexels stock, ffmpeg render. TUYỆT ĐỐI CẤM dùng dịch vụ trả phí (FLUX, OpenAI TTS, ElevenLabs) trừ khi user cho phép rõ ràng."
---

# vox-story-free — Full Pipeline Free 100%

## ⛔ LUẬT SẮT (TUYỆT ĐỐI KHÔNG VI PHẠM)

### Cấm tự ý dùng AI trả phí
- **KHÔNG BAO GIỜ** dùng `image_generate` (FLUX/Pixverse) trừ khi user nói "dùng FLUX" / "cho phép"
- **KHÔNG BAO GIỜ** dùng `video_generate` — tốn $ mà user không muốn
- **KHÔNG BAO GIỜ** dùng OpenAI TTS / ElevenLabs chính hãng — hỏi trước
- Nếu user nói **"Không dùng model tạo ảnh tốn phí nữa"** → CHẤM DỨT NGAY, chuyển Pexels stock / source frames
- Sai lầm đã mắc: dùng FLUX gen 6 ảnh không hỏi → user nhắc nhở → không tái phạm

### Thứ tự ưu tiên hình ảnh
1. ✅ **Ảnh thật từ video gốc** — extract frame **854x480** từ 720p stream (13-15 frame, cách ~90-100s). `-q:v 2` cho chất lượng cao.
2. ✅ **Cờ / màu đại diện quốc gia + text** — dùng PIL tạo background nếu không có ảnh phù hợp (xem `references/pil-backgrounds.md` và `references/economic-comparison-video.md`)
3. ✅ **Pexels stock photos** — CC0, chỉ dùng khi thực sự liên quan nội dung. Kiểm tra `file seg_XX.jpg` sau khi download (27 byte = HTML error)
4. ✅ **Stock video frames** — bg1.mp4 (stock market) đã có sẵn trên VPS
5. 🟡 **Text nền màu / PIL flag backgrounds / matplotlib chart** — chart cho scene có số, **cờ quốc gia + text** cho scene không số (xem `references/flag-backgrounds.md` và `references/economic-comparison-video.md`)
6. ❌ **FLUX / AI** — TUYỆT ĐỐI KHÔNG tự ý
7. ❌ **Màn hình đen** — KHÔNG BAO GIỜ để black screen làm background. Scene không số PHẢI có: cờ, bản đồ, hoặc PIL text nền màu

### VPS Disk
- Disk >90%: `rm -rf /root/vox-story/projects/*/clips/ /root/vox-story/projects/*/out/*.mp4 /root/source*.mp4`
- Disk >95% mà SSH mất kết nối: đợi 30-60s thử lại
- Không chạy đa luồng ffmpeg — VPS 1 core. `pkill ffmpeg` trước khi chạy mới

### ⚠️ OOM khi render 1080p trên VPS 2GB RAM (đã dính 2026-08-01)
- render.py mặc định zoompan ở `scale=3840:2160 ... s=1920x1080` — trên VPS 2GB RAM, video dài (2 phút+) có thể **OOM làm chết cả VPS** (SSH + ping fail, máy tự khởi động lại sau 2-5 phút)
- Triệu chứng: render in ra "clips concatenated → final", SSH treo `Connection timed out` (không phải connection refused), ping 100% loss
- **File final.mp4 thường đã tạo xong TRƯỚC khi chết** — sau khi VPS sống lại, kiểm tra `ls -la out/final.mp4` rồi upload, không cần render lại
- Phòng tránh: hạ config xuống 720p (`width:1280, height:720`) hoặc giảm `d=` zoompan khi video dài. Upload file lớn (27MB+) luôn chạy `background=true` + `notify_on_complete` — uguu.se cần 2-5 phút

### Manifest `image` field — KHÔNG prefix `images/`
- Khi tự gán ảnh vào manifest (thay vì chạy step images của pipeline): `s["image"] = "seg_01.jpg"` — **KHÔNG** ghi `"images/seg_01.jpg"` (render.py tự prepend `images/` → path thành `images/images/seg_01.jpg` → ffmpeg lỗi)
- Lỗi hiện ra: `subprocess.CalledProcessError` với `'/root/vox-story/projects/<slug>/images/images/seg_01.jpg'` trong traceback
- Sau khi sửa manifest: `rm -f projects/<slug>/clips/*.mp4 projects/<slug>/out/*.mp4` rồi render lại

## Giọng Đọc — Khuyến Nghị

| Giọng | Lệnh | Phí | Chất lượng |
|-------|------|:---:|:----------:|
| Jenny (en-US) | `edge-tts --voice en-US-JennyNeural --rate=-5% --pitch=+2Hz` | $0 | 7/10 — đủ dùng |
| Nam Minh (vi-VN) | `edge-tts --voice vi-VN-NamMinhNeural` | $0 | 7/10 |
| ElevenLabs (nếu mua) | Qua 11labs.id.vn Pro 99K/tháng (1M ký tự) | 99K/tháng | 9/10 |

## Kiến trúc Pipeline

```
projects/<slug>/script.txt
         ↓ segment.py (cắt script theo câu)
         ↓ voice.py   (edge-tts)
         ↓ timing     (word-count → start/end)
         ↓ align.py   (whisper → word timings — CẦN cho karaoke)
         ↓ karaoke.py (subs.ass — word-level highlighting)
         │
         ├── images  → Pexels / video frames (free)
         ├── chart   → matplotlib (line/bar/bar_race)
         ├── led     → OpenCV glow rim
         │
         ↓ render   (Ken Burns + chart + LED + sub)
         ↓ out/final.mp4
```

## Karaoke Subtitles (ASS) — Quan trọng: dùng `ass=` filter

⚠️ **CẬP NHẬT QUAN TRỌNG:** `subtitles=` filter trong ffmpeg **KHÔNG render karaoke `\k` tags** đúng cách trên một số phiên bản. Luôn dùng **`ass=`** filter cho ASS files.

```bash
# ĐÚNG - karaoke hoạt động:
ffmpeg ... -filter_complex "ass=out/subs.ass[v]" ...

# SAI - karaoke không hiển thị:
ffmpeg ... -vf "subtitles=out/subs.ass" ...
```

### Các bước cài đặt (1 lần)

1. **Patch align.py**: Thêm `m["words"] = [{ "w": t["s"], "s": t["start"], "e": t["end"] } for t in script]` trước `m["stats"].update(`
2. **Patch render.py**: Kiểm tra subs.ass trước, fallback subs.srt
3. **Thêm karaoke vào run.py**: import + choices + command handler
4. **Fix dấu phẩy đầu câu** trong `_dialogue()` của karaoke.py:
   ```python
   if cue and cue[0]["w"] and cue[0]["w"][0] in ".!?,;:\\'\"": cue[0]["w"] = cue[0]["w"].lstrip(".!?,;:\\'\" ")
   ```

### Quy trình render (final pass workaround + ass= cho karaoke)

```bash
# ⚠️ Render clips + concat (có thể timeout ở final pass)
python3.11 run.py render --slug <slug>

# Nếu dừng ở "clips concatenated" → final pass lỗi, làm thủ công:
source /root/voxenv/bin/activate

# QUAN TRỌNG: Dùng `ass=` filter thay vì `subtitles=` cho ASS files
# subtitles= filter KHÔNG render \k karaoke tags đúng cách
# ass= filter render chính xác vì nó xử lý ASS native
ffmpeg -y -i out/final.mp4 -i audio/voice.wav -i /path/to/tiger_cutout_2x.png \\\
  -filter_complex "[0:v][2:v]overlay=W-w-25:25:enable='between(t,0,999)'[vt];[vt]ass=out/subs.ass[vout]" \\\
  -map "[vout]" -map 1:a -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest -movflags +faststart \\\
  out/<slug>_final.mp4
```

### ❌ NHỮNG LỖI ĐÃ MẮC + CÁCH KHẮC PHỤC

| Lỗi | Hậu quả | Fix |
|-----|---------|-----|
| **Không xoá SRT cũ** | 2 lớp phụ đề chồng (trắng to + vàng nhỏ) | `rm -f out/subs.srt` trước render |
| **Font size 16** | Chữ quá nhỏ | Dùng **48** |
| **Dấu phẩy đầu dòng** | `,Nguyên nhân` thay vì `Nguyên nhân` | Patch `_dialogue()` trong karaoke.py — strip leading punctuation |
| **base_color = #FFFFFF** | Thấy cả trắng (chưa đọc) + vàng (đã đọc) = nhìn như 2 phụ đề | Đổi thành `#000000` — chỉ còn chữ vàng hiện ra |
| **Per-clip LED** | Render chậm gấp đôi, timeout liên tục | **BỎ LED** — không xứng đáng với thời gian. Chỉ giữ logo + sub |
| **Final pass không chạy** | Render dừng ở "clips concatenated", không có audio/sub | Xem `references/final-pass-workaround.md` — làm thủ công ffmpeg |
| **Không kiểm tra disk trước render** | SSH mất kết nối, crash | Kiểm tra `df -h /` trước — <90% mới render |
| **Font DejaVu Sans không có** | ASS không hiển thị | `fc-list \| grep -i dejavu` — nếu thiếu: `apt-get install fonts-dejavu-core` |
| **ass= vs subtitles=** | Karaoke `\k` tags không hoạt động | Dùng `ass=` filter thay vì `subtitles=` cho ASS files |

### Karaoke cho bài hát / nhạc (song karaoke)

Khi làm video karaoke từ bài hát (không phải giọng đọc), dùng `karaoke-video-2` skill cho alignment + render.

**Các tham số quan trọng cần tinh chỉnh:**

| Tham số | Mục đích | Giá trị thường dùng |
|---------|----------|:-------------------:|
| `--offset` | Dịch timing sớm hơn (giá trị âm) / muộn hơn (dương) | `-2.5` đến `-1.5` |
| `--no-next-line` | Ẩn dòng tiếp theo (giảm nhiễu) | `store_true` |
| `--crf` | Chất lượng nén (18=cao, 28=thấp) | `28` trên VPS 1 core |
| `--bg-preset` | Gradient nền (1-8) | `8` (tối, trang nghiêm) |
| `--highlight-color` | Màu chữ khi hát | `#E8A33D` (vàng gold) |

**Nguyên tắc timing:**
- Nhạc chạy trước lời → dùng `--offset -2.5` để lời xuất hiện sớm hơn 2.5s
- Lời hiện sai dòng → dùng `--no-next-line` để tắt preview dòng tiếp theo
- Whisper tiny cho tiếng Việt hát có accuracy rất thấp (~36%) → timing dựa trên word-count interpolation, không real timings
- Nếu dùng `karaoke_video.py` thuần (không align), timing dựa vào LRC timestamps + `effective_times()` interpolation

**Hardware:**`

**Cách 1 — dùng karaoke-video skill (nhanh):**
```bash
cd /root/karaoke
python3.11 karaoke_video.py --audio song.mp3 --lyrics lyrics.lrc --bg-preset 8 \
  --out karaoke.mp4 --font 'DejaVu Sans' --font-size 72 \
  --highlight-color '#E8A33D' --crf 28
```

**Cách 2 — dùng vox-story pipeline (chính xác hơn với Whisper):**
```bash
# Tạo project với script = lời bài hát (1 dòng = 1 câu lyrics)
mkdir -p projects/<slug>/{audio,images,data,clips,out}
cp song.mp3 projects/<slug>/audio/voice.wav

# ⚠️ KHÔNG dùng run.py segment — nó gộp các dòng lyrics (cắt theo punctuation)
# Tạo segment thủ công: mỗi dòng lyrics = 1 segment
# Viết custom segmenter (xem script karaoke-song-segment dưới đây)

# Sau đó chạy align + karaoke
python3.11 run.py align --slug <slug>
python3.11 run.py karaoke --slug <slug>

# Render với background đơn sắc + ass= filter
ffmpeg -f lavfi -i "color=size=1920x1080:rate=24:color=#1a1a2e" -t 257 \
  -c:v libx264 -preset ultrafast -crf 28 out/background.mp4

ffmpeg -i out/background.mp4 -i audio/voice.wav \
  -vf "ass=out/subs.ass" -c:v libx264 -preset ultrafast -crf 28 \
  -c:a aac -shortest out/karaoke_final.mp4
```

**Custom segmenter cho karaoke song (1 dòng = 1 segment):**
```python
import json
with open("projects/<slug>/script.txt") as f:
    lines = [l.strip() for l in f if l.strip()]
segments = []
for i, line in enumerate(lines, start=1):
    segments.append({"idx": i, "text": line, "words": len(line.split()),
                     "word_tokens": line.split()})
total_w = sum(s["words"] for s in segments)
dur = 257.23  # từ ffprobe audio
cur = 0.0
for s in segments:
    d = s["words"] / total_w * dur
    s["start"] = round(cur, 3); s["end"] = round(cur+d, 3)
    s["duration"] = round(d, 3); cur += d
with open("manifest.json", "w") as f:
    json.dump({"segments": segments, "stats": {"segments": len(segments),
              "words": total_w, "voice_seconds": round(dur, 2)}}, f, indent=2)
```

### Whisper models — kinh nghiệm thực tế

**openai-whisper (`import whisper`) vs faster-whisper (`from faster_whisper import WhisperModel`):**

| Model | Install size | RAM | Accuracy (VN hát) | Ghi chú |
|:------|:-----------:|:---:|:-----------------:|---------|
| `tiny` (faster-whisper) | 200MB | ~1GB | ~36% | Mặc định cũ, timing tệ |
| `small` (openai-whisper) | 461MB | ~2GB | ~50% | **Khả dụng** nếu disk >1.8GB free |
| `medium`/`large-v3` | ~1.5-3GB | ~3-4GB | ~70%+ | Cần nhiều RAM, không khả thi trên VPS 2GB |

**Cài đặt openai-whisper trên VPS:**
```bash
# Cần >1.8GB disk trống (torch + whisper ~1GB)
df -h /   # kiểm tra trước
pip3.11 install openai-whisper
# Model small được download tự động lần đầu (~461MB)
```

**Mẫu code transcribe + xuất LRC:**
```python
import whisper
model = whisper.load_model("small")
result = model.transcribe("audio.mp3", language="vi")
for seg in result["segments"]:
    m = int(seg["start"] // 60)
    s = seg["start"] % 60
    print(f"[{m:02d}:{s:05.2f}] {seg['text'].strip()}")
```

⚠️ **Dù dùng openai-whisper, timing cho tiếng Việt hát vẫn thiếu chính xác.** Text nhận dạng sai nhiều (VD: "tháng bảy" → "tháng bây", "mưa giăng" → "mưa răng"). Timing vẫn chủ yếu dựa trên word-count interpolation nếu match rate <50%. Nếu match <40% → timing không phải real timings.

### Config khuyến nghị

```json
{
  "karaoke": {
    "enabled": true, "mode": "highlight", "size": 48, "bold": true,
    "base_color": "#000000", "highlight_color": "#E8A33D", "margin_v": 80
  }
}
```

## LED Rim Effect

### Yêu cầu
```bash
pip install opencv-python numpy
```

### Các mode
| Mode | Hiệu ứng | Khuyến nghị |
|------|----------|:-----------:|
| `flash` | Sáng bật → tắt dần (hard attack, long tail) | Tin tức |
| `pulse` | 2 nhịp mềm, 0.8s, intensity 0.7 | ✅ **Tốt nhất** |
| `sweep` | Vệt sáng chạy quanh viền | Cần xử lý thêm |

**Config:** `mode: pulse, duration: 0.8, thickness: 6, glow: 18, intensity: 0.7`

### Tích hợp LED

⚠️ **Vấn đề đã biết:** LED ở final-pass chỉ chạy 1 lần ở đầu video, không chạy ở mỗi cut. Giải pháp:

| Cách | Mô tả | Tốc độ |
|:----:|-------|:------:|
| Per-clip | Overlay LED lên mỗi clip riêng sau Ken Burns (sửa _clip) | 🐢 Chậm gấp đôi |
| Multi-enable | `stream_loop -1` + `enable` expression với từng cut timestamp | 🟡 Trung bình |
| Đơn giản | Chỉ flash đầu video + bỏ qua LED | 🚀 Nhanh — **khuyến nghị** |

**Cách thực hành đơn giản:**
1. Render clip bình thường (không LED)
2. Concatenate
3. Thêm audio + logo
4. Bỏ qua LED — hiệu ứng không xứng đáng với thời gian render gấp đôi
- **Per-clip** (chậm gấp đôi): overlay LED lên mỗi clip riêng sau Ken Burns
- **Final-pass**: `stream_loop -1` + enable tại các cut timestamp

## Video Review (có trích video gốc + chart phân tích)

### Quy trình chuẩn

```bash
# 1. Tải 720p (có audio)
yt-dlp -f 136+140 --no-playlist -o source_hd.mp4 URL

# 2. Extract 13-15 frame chất lượng cao (854x480, cách ~90-100s)
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13; do
  t=$((i*100+30))
  ffmpeg -y -ss $t -i source_hd.mp4 -frames:v 1 -q:v 2 -s 854x480 source_$(printf '%02d' $i).jpg
done

# 3. Gán 100% scene bằng source frames — KHÔNG dùng FLUX
# 4. Viết script riêng — lấy Ý TƯỞNG từ video gốc, KHÔNG copy nguyên transcript
```

### 📊 Chart phân tích — BẮT BUỘC cho review có số liệu

Khi nội dung có **so sánh dữ liệu** (thu nhập, chi phí, tỷ lệ tiết kiệm, số năm...), **PHẢI** vẽ bar chart để minh hoạ:

```python
# CSV 2 hàng: scenario, years_to_retire
chart = {
    "type": "bar",
    "data": "data/retire_data.csv",
    "name": "scenario",
    "value": "years_to_retire",
    "title": "Years to Retire by Savings Rate",
    "value_format": "{:,.0f}"
}
# Gán vào scene tương ứng trong manifest:
# s["chart"] = chart; s["image"] = None
```

🔑 **Nguyên tắc:** Số liệu trong review phải được **phân tích + trực quan hoá** bằng chart, không đọc số suông.

### Cấu trúc review video

| Phần | Nội dung | Visual |
|:----:|----------|:------:|
| Mở đầu | Giới thiệu nhân vật + luận điểm chính | Ảnh chân dung từ video |
| Thân bài | Phân tích số liệu, so sánh | **Bar chart động** |
| Kết luận | Bài học rút ra | Ảnh từ video |

### Lưu ý khi thay đổi manifest (thêm chart / đổi image)

Sau khi sửa manifest (thêm chart, đổi image mapping), **PHẢI**:
1. Xoá clips cache: `rm -f projects/<slug>/clips/*.mp4`
2. Xoá final cũ: `rm -f projects/<slug>/out/final.mp4`
3. Chạy lại align + karaoke (nếu đã có word timings)
4. Chạy lại render

### Lưu ý

- 13 segments = 13 source frames (match số lượng)
- Nếu có 2 chart → 2 scene sẽ không có image (chart tự render clip)

## Video Tin Tức Tiếng Việt

```bash
# Giọng Nam Minh
edge-tts --voice vi-VN-NamMinhNeural --file script.txt --write-media audio/voice.wav

# Align với tiếng Việt
# Config: cfg["align"]["language"] = "vi"

# Ảnh nền: frame từ stock video / Pexels
# Không cần karaoke nếu script ngắn (<90s)
# Luôn có logo hổ góc trên-phải
```

### Bản tin từ link web — lấy ảnh từ CHÍNH trang gốc (đã làm 2026-08-01)
Khi user gửi link bài báo/trang web để làm bản tin, **ưu tiên curl ảnh từ chính trang đó** (minh hoạ đúng nội dung, có nguồn) trước khi nghĩ đến Pexels:
```bash
# 1. web_extract để lấy nội dung + tìm URL ảnh trong bài
# 2. Curl ảnh trực tiếp (đường dẫn từ bài), đổi User-Agent nếu 403:
curl -sL "URL_ANH" -o images/bgX.png -H "User-Agent: Mozilla/5.0"
# 3. Resize về 854x480 (crop center giữ tỷ lệ 854/480):
python3 -c "
from PIL import Image
img = Image.open(src).convert('RGB')
w, h = img.size; target = 854/480
if w/h > target: nw = int(h*target); x = (w-nw)//2; img = img.crop((x,0,x+nw,h))
else: nh = int(w/target); y = (h-nh)//2; img = img.crop((0,y,w,y+nh))
img = img.resize((854,480), Image.LANCZOS); img.save(dst, quality=90)"
```
Ảnh gốc thường rất lớn (6000x3000) — luôn resize trước khi đưa vào pipeline.

### ⚖️ Chủ đề chính trị nhạy cảm — disclaimer BẮT BUỘC (đã làm 2026-08-01)
Khi bản tin về chủ đề nhạy cảm (chính trị, tranh cãi, cáo buộc): user đồng ý/duyệt thêm **disclaimer rõ ràng ở cuối video**: nguồn là ai, phản ánh quan điểm nào, kết luận vẫn gây tranh cãi, video chỉ để thông tin không phải lời khuyên. Script nên trung lập: "báo cáo cáo buộc X" thay vì khẳng định X là sự thật. Giọng đọc nghiêm túc (`--rate=-5%`, không pitch) — KHÔNG dùng giọng hài cho tin tức nghiêm trọng.

## Phát Hiện + Sửa Lỗi "2 Phụ Đề"

Khi user báo "có 2 loại phụ đề", nguyên nhân:

| Triệu chứng | Nguyên nhân | Fix |
|:-----------|:------------|:----|
| Chữ trắng to + chữ vàng nhỏ hơn | SRT cũ chưa xoá + ASS đè lên | `rm -f projects/SLUG/out/subs.srt` |
| Chữ trắng (chưa đọc) + vàng (đã đọc) | Karaoke bình thường — 1 track, 2 màu | base_color=`#000000` để ẩn chữ chưa đọc |
| Dấu phẩy/gạch đầu dòng lạ | Word boundary sai ở align → patch karaoke.py | Strip punctuation từ first word của mỗi cue |

**Luôn kiểm tra trước khi upload:**
```bash
ls projects/SLUG/out/subs.*   # Nếu có cả .srt và .ass → xoá .srt
```

### Reference files
- `references/pexels-download-pitfalls.md` — Pexels curl download: 27-byte HTML error, working URLs, fallback strategy
- `references/make-money-online.md` — Make Money Online niche workflow + chart data
- `references/subtitle-debug.md` — Debug checklist khi không thấy phụ đề
- `references/economic-comparison-video.md` — Economic comparison video structure (VN vs TH pattern)
- `references/pil-backgrounds.md` — Python PIL background generation for non-chart scenes (flags, text, word-wrap)
- `references/vietnamese-text-pil.md` — Vietnamese Unicode text rendering with PIL: word-wrap, font sizing, proper encoding (CRITICAL: write .py file locally, NOT inline in bash)
- `references/flag-backgrounds.md` — Flag drawing code (VN, TH, split flags) + zoompan animation
- `references/ass-vs-subtitles-filter.md` — Critical: `ass=` vs `subtitles=` filter for karaoke rendering
- `references/final-pass-workaround.md` — Workaround khi render timeout ở "clips concatenated"
- `references/karaoke-song-alignment.md` — Whisper alignment + karaoke song render workflow

## Vietnamese Text Rendering với PIL

⚠️ **Vietnamese Unicode text trong PIL — vấn đề thường gặp:**

1. **Encoding:** Viết script local (.py) rồi scp lên VPS. KHÔNG gõ Vietnamese text trực tiếp trong bash -c "..." — sẽ bị mojibake
2. **Word wrap:** 640px width, font size 32-36: max ~40 ký tự/dòng. Dùng bounding box để đo:
   ```python
   bbox = draw.textbbox((0,0), test_line, font=font)
   if bbox[2] > 580:  # ngắt dòng
   ```
3. **Font:** DejaVu Sans hỗ trợ Vietnamese đầy đủ. Kiểm tra: `fc-list | grep -i dejavu`
4. **Shadow:** Thêm text shadow (đen +2px) để đọc được trên nền sáng

### Hiệu ứng cờ động cho scene mở đầu + Flag backgrounds

Xem `references/flag-backgrounds.md` cho code đầy đủ.

Khi scene 1 là cờ đôi (2 quốc gia), tạo hiệu ứng **zoompan nhẹ** để cờ không bị tĩnh:

```bash
# Tạo ảnh cờ đôi 640x360 (ví dụ VN trái, TH phải)
# Sau đó dùng zoompan để tạo chuyển động nhẹ:
ffmpeg -y -loop 1 -i images/split_flag.png \
  -vf "zoompan=z=zoom+0.005:x=iw/2-(iw/zoom/2):y=ih/2-(ih/zoom/2):d=342,scale=640:360" \
  -t 11.4 -c:v libx264 -crf 22 -preset ultrafast -pix_fmt yuv420p clips/clip_0001.mp4
```

Sau đó concat thủ công (render pipeline sẽ ghi đè clip nếu chạy lại):
```bash
ffmpeg -f concat -safe 0 -i clips/clips.txt -c copy out/video_silent.mp4
```

### Economy Comparison Videos (VN vs TH pattern)

Khi làm video so sánh kinh tế giữa 2 quốc gia:

### Scene structure
| Phần | Scene | Visual |
|:----:|:-----:|--------|
| Hook | 1 | **Cờ đôi + text** — 2 cờ không chồng lên nhau (VN trái, TH phải) |
| GDP | 2 | **Line chart** — growth over 5 years |
| FDI | 4 | **Bar chart** — VN vs TH |
| Exports | 5 | **Bar chart** |
| Tourism | 6 | **Bar chart** |
| Debt/Demo | 7 | **Bar chart** |
| Non-data | 3,8-12 | **Cờ quốc gia + text** |
| End | 12 | Disclaimer |

### Flag background creation
```python
from PIL import Image, ImageDraw

# VN flag: red bg + yellow star
# TH flag: 5 horizontal stripes (red/white/blue/white/red)
# Split: VN on left half, TH on right half

def draw_vn_flag(img):
    # Red background + 5-point yellow star
    draw = ImageDraw.Draw(img)
    draw.rectangle([0,0,640,360], fill=(218,37,29))
    # 5-point star polygon
    import math
    points = []
    for i in range(10):
        angle = math.pi/2 - i * math.pi/5
        r = 60 if i % 2 == 0 else 25
        points.append((320 + r*math.cos(angle), 180 - r*math.sin(angle)))
    draw.polygon(points, fill=(255,255,0))

def draw_th_flag(img):
    draw = ImageDraw.Draw(img)
    h = 360
    stripes = [(0, h//6, (165,25,49)), (h//6, h*2//6, (244,245,248)),
               (h*2//6, h*4//6, (36,45,97)), (h*4//6, h*5//6, (244,245,248)),
               (h*5//6, h, (165,25,49))]
    for y1, y2, c in stripes:
        draw.rectangle([0, y1, 640, y2], fill=c)

def draw_split_flag(img, left_fn, right_fn):
    left = Image.new("RGB", (320, 360))
    right = Image.new("RGB", (320, 360))
    left_fn(left); right_fn(right)
    img.paste(left, (0, 0)); img.paste(right, (320, 0))
```

### Chart data format for economy videos
```csv
# GDP growth: 2 series, one per country
year,vietnam,thailand
2021,366,506
2022,406,528

# Comparison: 2 rows, one bar per country
country,exports
"Vietnam",405
"Thailand",312
```

### Không dùng Pexels chung chung
- Scene Việt Nam → 🇻🇳 Cờ VN (không phải ảnh phố Hà Nội)
- Scene Thái Lan → 🇹🇭 Cờ Thái (không phải ảnh Bangkok)
- Scene so sánh → 🏳️ Cờ đôi kết hợp
- Scene có số liệu → 📊 CHART (bỏ ảnh hoàn toàn)

## Render Performance — Preset ảnh hưởng lớn

| Preset | Tốc độ (1 core) | File size | Dùng khi |
|:------:|:----------------:|:---------:|----------|
| `ultrafast` | ~2-3x realtime | Lớn hơn | **Mặc định** — chart, karaoke, mọi thứ |
| `medium` | ~0.2-0.3x realtime | Nhỏ hơn | CHỈ nếu cần chất lượng tối đa |
| `veryfast` | ~1-1.5x realtime | Trung bình | Tốt, nhưng ultrafast là đủ |

**Kết luận:** Luôn dùng `-preset ultrafast -crf 28` trên VPS 1 core. Preset `medium` với 1 core mất 10-15 phút cho video 4 phút — không xứng đáng.

## Virtualenv & Disk Cleanup

**Voxenv 3.3GB là thủ phạm** — xoá nó giải phóng 8GB+:
```bash
rm -rf /root/voxenv/   # Giải phóng 3.3GB
rm -rf /root/.cache/   # Giải phóng thêm 1-2GB
```

Sau khi xoá, pip vẫn dùng được từ system Python (`/usr/lib/python3.11/`).

## Chart Rendering: font weight warning (benign)

Khi render chart, matplotlib log "Failed to find font weight 600, now using 700."
Đây là warning vô hại — DejaVu Sans không có Bold 600, chỉ có Bold 700.
Không cần fix, không ảnh hưởng kết quả.

## Chart Rendering Performance

⚠️ **Chart rendering rất chậm trên VPS 1 core:**

| Chart type | Duration | Real time (1 core) | Speed |
|:-----------|:--------:|:------------------:|:-----:|
| Line (2 series, 5 points) | ~11s | ~45-60s | 0.2-0.25x |
| Bar (4 bars) | ~8s | ~30-40s | 0.2-0.25x |
| Bar race (15 periods) | ~10s | ~60-90s | 0.1-0.15x |

**Chiến thuật:**
- Nếu có nhiều chart (5+), render từng chart riêng lẻ trước, concat sau
- Hoặc render trên laptop (4+ core là 5-10x nhanh hơn)
- Đừng timeout 60s cho chart render — dùng 120s+
- Tránh bar_race nếu không thực sự cần — chậm nhất

| Vấn đề | Fix |
|--------|-----|
| `-vf` + `-filter_complex` cùng output | Gộp vào 1 filter_complex duy nhất |
| Dollar signs `$` trong drawtext | Dùng `textfile=` thay vì `text=` |
| MP4 không stream được | `-movflags +faststart` |
| Image naming: seg_1 vs seg_001 | Đồng bộ format (`%02d` vs `%03d`) |
| uguu.se upload >30s | Fallback `tmpfiles.org` |
| 2 subtitles | Xoá SRT, chỉ giữ ASS |

## Chi phí

| Thành phần | Phí |
|------------|:---:|
| edge-tts | $0 |
| faster-whisper | $0 |
| matplotlib chart | $0 |
| Pexels stock | $0 |
| OpenCV LED | $0 |
| FLUX 2 (chỉ khi được phép) | ~$0.02/ảnh |
| **Video 2 phút (không FLUX)** | **$0** |
