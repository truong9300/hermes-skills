---
name: youtube-video-review
description: "Pipeline review video YouTube — trích ảnh từ video gốc chất lượng cao + script commentary riêng + chart + karaoke. 100% $0."
---

# youtube-video-review — Pipeline Review YouTube Video

## ⚠️ CẬP NHẬT 2026-07-31 — VPS đã đổi cấu trúc (bắt buộc đọc)
- **`run.py` ĐÃ XOÁ** khỏi /root/vox-story — chỉ còn `pipeline/` + `projects/`. KHÔNG chạy `python3.11 run.py segment/align/karaoke/render --slug` nữa.
- **`/root/voxenv` ĐÃ XOÁ** — dùng python3.11 hệ thống, KHÔNG `source /root/voxenv/bin/activate`.
- **`Project()` đổi signature:** `Project(cfg: dict)` — KHÔNG truyền slug string. `Project("slug")` → `TypeError: string indices must be integers`. Phải:
  ```python
  from pipeline.common import load_config, Project
  cfg = load_config("/root/vox-story/projects/<slug>/config.json")  # copy config.json vào project rồi sửa slug
  p = Project(cfg)
  ```
- **Voice ElevenLabs KHÔNG cấu hình** — config.json vẫn `PUT_YOUR_ELEVENLABS_VOICE_ID_HERE` → `pipeline.voice.build()` chết với "Set voice.voice_id". Bỏ qua module voice, dùng **edge-tts trực tiếp** (mục 6 dưới).
- **align dùng faster-whisper** (cài hệ thống, không cần torch) — `pipeline/align.py` chạy tốt.
- Cách chạy từng bước chuẩn hiện tại (segment/align/karaoke/render): gọi module trực tiếp bằng python snippet, hoặc dùng script `scripts/run_pipeline.py` (upload lên VPS rồi chạy). Script này tự segment → edge-tts voice → timing manifest theo voice thực → align → karaoke; render chạy riêng (xem comment cuối script).

## Quy tắc vàng
- **Ảnh thật từ video gốc** — KHÔNG dùng FLUX / AI
- **Script riêng** — lấy ý tưởng, không copy transcript
- **Fair use** — trích dẫn, commentary, giáo dục
- **Quality>Speed** — tải 720p, frame 854x480 (`-q:v 2`)
- **Số liệu phải có chart** — review có so sánh dữ liệu → vẽ bar chart

## Quy trình

### 1. Lấy thông tin video
```bash
yt-dlp --print "%(title)s %(channel)s %(duration)s" "URL"
```

### 2. Đọc transcript (lấy ý tưởng)
```bash
python3 /path/to/fetch_transcript.py "URL" --language en --text-only
```

### 3. Tải video 720p
```bash
yt-dlp -f 136+140 --no-playlist -o /root/source_hd.mp4 "URL"
```

### 4. Extract 13-15 frame 854x480
```bash
mkdir -p projects/<slug>/images
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13; do
  t=$((i*100+30))
  ffmpeg -y -ss $t -i /root/source_hd.mp4 -frames:v 1 -q:v 2 -s 854x480 projects/<slug>/images/source_$(printf "%02d" $i).jpg
done
```

### 5. Viết script (~300-360 từ, ~2 phút)
Hook mạnh → Bối cảnh → Số liệu (2 chart) → Phân tích → Kết luận → Disclaimer
Tiếng Việt: Nam Minh | Tiếng Anh: Jenny (-5% rate)

### 6. Segment + Voice
```bash
cd /root/vox-story && cp config.json projects/<slug>/  # rồi sửa "slug" trong config.json thành <slug>
# Segment (gọi module trực tiếp — run.py đã xoá):
python3.11 -c "
import sys, json; sys.path.insert(0, '/root/vox-story')
from pipeline.common import load_config, Project
from pipeline.segment import build as seg
p = Project(load_config('/root/vox-story/projects/<slug>/config.json'))
seg(p)
"
# Voice — KHÔNG dùng pipeline.voice (ElevenLabs chưa config), edge-tts trực tiếp:
mkdir -p projects/<slug>/audio
edge-tts --voice vi-VN-NamMinhNeural --rate=-5% --file projects/<slug>/script.txt --write-media projects/<slug>/audio/voice.wav
```

### 7. Setup manifest (timing + source frames + chart)
Tạo setup.py trong project:
```python
import json
m=json.load(open("projects/<slug>/manifest.json"))
total_w=sum(s["words"] for s in m["segments"])
wps=total_w/DURATION
cur=0.0
for s in m["segments"]:
    dur=s["words"]/wps
    s["start"]=round(cur,3); s["end"]=round(cur+dur,3)
    s["duration"]=round(dur,3); cur+=dur
for s in m["segments"]:
    s["image"]=f"source_{s['idx']:02d}.jpg"; s["chart"]=None
```

**CSV formats for chart data:**
- Bar chart (compare 2 items): `name,value` → `"High earner",43` / chart keys: `name`, `value`
- Line chart (trend over time): `year,series1,series2` → `2021,366,506` / chart keys: `x`, `series`
- Col names must match keys in chart spec dictionary

**Chart spec mẫu:**
```python
chart = {
    "type": "bar",
    "data": "data/retire_data.csv",
    "name": "name",       # CSV column for labels
    "value": "value",     # CSV column for values
    "title": "Years to Retire by Savings Rate",
    "value_format": "{:,.0f}"
}
for s in m["segments"]:
    if s["idx"] in [4,5]:
        s["chart"]=chart; s["image"]=None
```

### 8. Karaoke — dùng `ass=` filter
```bash
cd /root/vox-story
python3.11 -c "
import sys; sys.path.insert(0, '/root/vox-story')
from pipeline.common import load_config, Project
from pipeline.align import build as align_b
from pipeline.karaoke import build as karaoke_b
p = Project(load_config('/root/vox-story/projects/<slug>/config.json'))
align_b(p); karaoke_b(p)
"
rm -f projects/<slug>/out/subs.srt  # BAT BUOC: xoa SRT cu
```

**Lưu ý:** duration trong manifest phải khớp voice thực — sau khi tạo voice.wav, chạy setup manifest với `DURATION = ffprobe voice.wav` (không đoán 120s). align cần faster-whisper (đã cài hệ thống).

**ass= vs subtitles=**: `subtitles=` filter khong render `\k` karaoke tags chinh xac. `ass=` filter render dung vi no xu ly ASS native. Luon dung `ass=` cho ASS files.

### 9. Render + Logo
```bash
cd /root/vox-story
rm -f projects/<slug>/clips/*.mp4 projects/<slug>/out/final.mp4
python3.11 -c "
import sys; sys.path.insert(0, '/root/vox-story')
from pipeline.common import load_config, Project
from pipeline.render import build as render_b
p = Project(load_config('/root/vox-story/projects/<slug>/config.json'))
render_b(p)
"
# Neu dung o "clips concatenated" -> final pass loi, lam thu cong (khong co voxenv, chay truc tiep):
ffmpeg -y -i projects/<slug>/out/video_silent.mp4 \
  -i projects/<slug>/audio/voice.wav \
  -i /root/vox-story/projects/tiger/images/tiger_cutout_2x.png \
  -filter_complex "[0:v][2:v]overlay=W-w-25:25:enable='between(t,0,999)'[vt];[vt]ass=projects/<slug>/out/subs.ass[vout]" \
  -map "[vout]" -map 1:a \
  -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest -movflags +faststart \
  projects/<slug>/out/<slug>_final.mp4
```

### 10. Upload
```bash
curl -s -F 'files[]=@projects/<slug>/out/<slug>_final.mp4' https://uguu.se/upload
# Fallback: curl -s -F 'file=@...' https://tmpfiles.org/api/v1/upload
```

## 11. Chèn clip gốc vào video review (user THÍCH — đã duyệt 2026-07-31)

User: "Tôi thấy khá hay. Nếu làm dài thêm cắt 1 đoạn video gốc được không?" → ĐƯỢC. Fair use: trích ngắn ~30s từ video gốc 14:33 (~3.4%) + commentary riêng.

Quy trình (không cần re-render toàn bộ — cắt + concat):
```bash
# 1. Tìm đoạn hay: đọc transcript có timestamp → chọn đoạn nói đúng chủ đề chính
#    (vd: Zelensky 30.000 quân NK nằm ở 1:25-1:55)
# 2. Cắt clip gốc 30s (giữ audio bản tin gốc — tăng chân thực):
ffmpeg -y -ss 85 -t 30 -i source_hd.mp4 -c copy projects/<slug>/out/source_clip.mp4
# 3. Cắt final.mp4 tại biên segment (vd 35.5s — hết scene 4, trước chart):
ffmpeg -y -ss 0 -t 35.5 -i out/final.mp4 -c copy out/part1.mp4
ffmpeg -y -ss 35.5 -i out/final.mp4 -c copy out/part2.mp4
# 4. Concat 3 phần:
printf "file 'part1.mp4'\nfile 'source_clip.mp4'\nfile 'part2.mp4'\n" > out/concat.txt
ffmpeg -y -f concat -safe 0 -i out/concat.txt -c copy out/review_extended.mp4
```
- Vị trí chèn hợp lý: sau scene phân tích chính, trước chart
- Có thể chèn nhiều đoạn — mỗi đoạn cắt + concat thêm 1 lần
- Verify: extract frame giữa clip chèn → vision_analyze phải thấy cảnh gốc (logo bản tin, Breaking News)

## Transcript tiếng Việt — dùng yt-dlp (không cần fetch_transcript.py)

```bash
yt-dlp --skip-download --write-auto-subs --sub-langs "vi,en" --sub-format vtt -o "transcript.%(ext)s" "URL"
# Parse VTT (bỏ tag HTML, bỏ dòng thời gian, dedupe lặp 3 lần — VTT VN hay lặp):
python3 -c "
import re
text = open('transcript.vi.vtt', encoding='utf-8').read()
text = re.sub(r'<[^>]+>', '', text)
lines = [l.strip() for l in text.splitlines() if l.strip() and '-->' not in l and not l[0].isdigit()]
print(' '.join(lines))
"
```

## Chọn frame — dùng contact sheet + vision (thay vì mù mịt)

Skill cũ extract `i*100+30` cho video dài — nhưng frame có thể mờ/trống/logo. Làm chuẩn:
```bash
# 1. Extract frame mỗi 60s (i*60+30 cho video 14 phút):
for i in 1..13; do ffmpeg -y -ss $((i*60+30)) -i source.mp4 -frames:v 1 -q:v 2 -s 854x480 f_$i.jpg; done
# 2. Ghép contact sheet 4x4 (PIL) → vision_analyze → chọn frame RÕ, đúng nội dung,
#    loại frame mờ/trống/studio-only
# 3. Chỉ giữ 13 frame đẹp nhất, đặt tên source_01..13.jpg theo THỨ TỰ KỊCH BẢN
#    (frame đẹp nhất cho hook scene 1, frame số liệu cho chart scenes)
```

## Kỹ thuật mở rộng: chèn clip gốc + narration riêng (2026-07-31)

Khi user muốn video dài hơn: cắt 1-2 đoạn ngắn từ video gốc (fair use, <5% tổng thời lượng) chèn vào giữa review:

```bash
# 1. Tìm đoạn hay: dùng transcript VTT (yt-dlp --write-auto-subs) + grep nội dung
# 2. Cắt clip gốc có audio (bỏ audio gốc bản tin):
ffmpeg -y -ss 85 -t 33 -i source.mp4 -c copy out/source_clip.mp4
# 3. Viết narration riêng (~30s = ~4 câu), TTS:
edge-tts --voice vi-VN-NamMinhNeural --rate=-5% --file clip_narration.txt --write-media out/clip_voice.wav
# 4. Thay audio clip bằng giọng đọc (voice dài hơn clip -> -shortest):
ffmpeg -y -i out/source_clip.mp4 -i out/clip_voice.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/clip_voiced.mp4
# 5. Cắt final thành 2 phần tại điểm chèn + concat 3 phần (part1 + clip + part2)
```

**Lưu ý:**
- Chọn đoạn clip có visual mạnh (phóng tên lửa, khói bom, Breaking News) — không cần lời thoại gốc
- Narration nói LẠI nội dung clip (giọng đọc riêng = giọng kênh, không phải tiếng bản tin) → chuyên nghiệp hơn
- Điểm chèn: sau scene giới thiệu chủ đề, trước chart — hợp storytelling
- Cắt `-c copy` (không re-encode) nhanh; concat cùng codec thì không cần re-encode

## Video dài (5 phút) — scale rule (2026-07-31)

- Script ~800 từ ≈ 5 phút → 28 segments (không phải 13). Segment tự chia theo câu, word count.
- **Số frame KHÔNG cần bằng số segments:** trích 18 frame, xoay vòng cho segment vượt quá:
  ```python
  imgs = sorted([f"source_{i:02d}.jpg" for i in range(1,19)])
  for s in m["segments"]:
      if s["chart"]: continue
      s["image"] = imgs[(s["idx"]-1) % len(imgs)]   # xoay vòng, không để image rỗng
  ```
- Chart đặt ở segments chứa "hệ lụy/số liệu" — với 28 segments là idx ~9-10 (không phải 4-5 như bản 13 segments)
- DURATION luôn lấy từ `ffprobe voice.wav` thực tế — không ước lượng theo từ

## Cấu trúc video (13 segments)
| Scene | Nội dung | Visual |
|:-----:|----------|:------:|
| 1 | Hook | Source frame |
| 2-3 | Bối cảnh | Source frame |
| 4-5 | Số liệu + so sánh | Chart bar |
| 6-12 | Phân tích + KL | Source frame |
| 13 | Disclaimer | Source frame |

## ⚠️ Những lỗi dễ mắc

| Lỗi | Fix |
|-----|:---:|
| **Quên xoá SRT** → 2 phụ đề chồng | `rm -f out/subs.srt` trước render |
| **Dùng `subtitles=` thay vì `ass=`** → karaoke không chạy | Dùng `ass=` filter cho ASS files |
| **Lưu manifest xong không xoá clips cũ** → chart/image không update | `rm -f clips/*.mp4 out/final.mp4` rồi mới render |
| **Ảnh Pexels tải về bị lỗi (27 byte HTML)** | Kiểm tra `file seg_XX.jpg` — phải là JPEG, nếu HTML → thay URL khác |
| **Final pass timeout** → dừng ở "clips concatenated" | Làm thủ công: ghép audio + logo + sub bằng ffmpeg |
| **Chart render quá chậm (VPS 1 core)** | Line chart ~0.25x, Bar chart ~0.2x. Dùng timeout 120s+ |
| **Không xoá final.mp4 sau khi chỉnh manifest** | Render dùng cache clip cũ → không áp dụng thay đổi |
| **SSH reset giữa lúc render background** (connection reset / broken pipe, exit 255) | KHÔNG chạy lại vội — render vẫn hoàn thành trên VPS. Check: `ls projects/<slug>/clips/*.mp4 | wc -l` (phải = số segments) + `ls out/final.mp4` + `ffprobe duration`. Chỉ chạy lại nếu thiếu file |
| **Upload file 33MB+ timeout** (curl exit 28) | Chạy upload trong background: `curl -s --max-time 600 -F 'files[]=@out/final.mp4' https://uguu.se/upload` với notify_on_complete — VPS upload ~33MB mất 2-5 phút |

## Chart chậm — cần biết

Trên VPS 1 core, matplotlib chart render rất chậm:
- Line chart 2 series, ~11s: ~45-60s thực tế (0.2-0.25x)
- Bar chart 4 bars, ~8s: ~30-40s thực tế
- Tổng 5 chart = ~5 phút render

Giải pháp: Nếu có >3 chart, giảm fps chart hoặc render local.

## Chi phí: $0
