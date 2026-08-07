---
name: karaoke-video-timing
description: "Làm video karaoke chính xác: WhisperX word-timing trên VPS (forced-alignment wav2vec2 tiếng Việt) → map lời gốc → nền ảnh từ video (crop bỏ logo/ticker) + Ken Burns + crossfade → burn ASS karaoke → upload. Dùng khi cần video karaoke khớp nhạc hơn 80% hoặc ghép nền video TV vào karaoke."
---

# Karaoke Video — WhisperX Timing + Nền Video TV

> 📎 Liên quan: `references/manim-vps-vietnamese.md` — Manim CE trên VPS với tiếng Việt (get_axis_labels fail, cài texlive, render `-a`) — dùng khi user yêu cầu video kiểu Manim/3Blue1Brown.

## Bài học quan trọng (2026-07-31)
- **Cách chính xác nhất (95-100%):** User nghe nhạc + báo 5-8 mốc thời gian cụ thể ("dòng X lúc phút:giây") → build LRC với anchor + nội suy tuyến tính theo index giữa các anchor. Nhanh hơn hẳn WhisperX (chỉ ~80%).
- Để user xác định mốc: burn đồng hồ `drawtext` hiển thị `%{pts\:hms}` góc trên phải.
- **Pitfall drawtext:** `%{pts\:hms}` phải bọc nháy đơn `text='%{pts\:hms}'` + dùng `-filter_complex_script file.txt` (qua shell `$(cat)` bị nuốt backslash). Font Bold (`DejaVuSans-Bold.ttf`) lỗi → dùng `DejaVuSans.ttf`.
- **Pitfall ass+drawtext cùng lúc:** drawtext sau ass filter KHÔNG hiện → render 2 pass (pass 1 timer, pass 2 ass).
- WhisperX trên nhạc hát: VAD lọc hết → chỉ bắt ~109 từ/4 phút, quá thưa để map từng dòng. Chỉ dùng làm mốc đầu (6-7s).

## Voiceover/TTS (video tin tức) — KHÔNG dùng WhisperX, dùng faster-whisper

**Phát hiện (2026-07-31):** WhisperX VAD cũng lọc cả **giọng đọc TTS** — 43s voiceover chỉ bắt được 31 từ! Với speech/TTS (không phải nhạc hát), bỏ hẳn WhisperX, dùng **faster-whisper trực tiếp** — nhanh, đầy đủ từ, không cần wav2vec2 align:

```python
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    "voice.wav", language="vi",
    word_timestamps=True,   # ← bắt buộc để có word-level timing
    vad_filter=False,       # ← QUAN TRỌNG: tắt VAD nếu không nó lọc mất từ
)
words = []
for seg in segments:
    for w in (seg.words or []):
        words.append({"word": w.word, "start": round(w.start,3), "end": round(w.end,3)})
```

- Đây là pipeline chuẩn cho **video tin tức word-highlight** (chữ sáng từng từ theo giọng đọc)
- Với TTS (edge-tts), script đã biết trước → timing gần như 100% chuẩn
- Model `medium` đủ cho CPU; speech ngắn (43s) chạy nhanh hơn nhiều so với nhạc

### Pitfall: chữ tràn màn hình (user complaint thật — "chữ tràn màn hình")

Font ASS 60 + câu dài (tin tức) → chữ tràn khỏi màn hình. Fix:
- **Font 40** cho câu dài kiểu tin tức (60 chỉ OK cho câu ngắn karaoke nhạc)
- **Word-wrap:** chia nhóm từ thành nhiều hàng ≤30 ký tự/hàng, mỗi hàng 1 Dialogue riêng:
  ```python
  rows = split_words_for_wrap(g, MAX_CHARS_PER_LINE=30)
  for ri, row in enumerate(rows):
      y = H - 100 - (len(rows)-1)*(FONT+8) + ri*(FONT+8)   # ← ĐÁY màn hình (user chốt)
  ```
- **Vị trí chữ: user chốt "cố định phía ĐÁY màn hình"** (y ≈ H-100), KHÔNG phải giữa. Các dòng nhiều hàng xếp chồng lên nhau từ đáy lên, không chia quanh tâm.
- Khi nhóm câu: gap threshold 0.4s (không phải 1.0s) — câu tin tức liền nhau, 1.0s gộp hết thành 1 dòng siêu dài

### Nền "bản tin gốc" khi không chụp được màn hình

FB chặn headless (selenium treo, Graph API thiếu `pages_read_engagement`) → **tái tạo card digest bằng PIL**: header xanh `#1877f2` + từng tin là card trắng `#f7f9fc` viền `#e4e8ef` + footer. Đủ "giống bản tin gốc" làm nền, chữ karaoke đè lên vẫn đọc được.

### Build ASS word-level từ words.json (tin tức) — 4 PITFALL lớn đã gặp

Dùng text **script gốc** (edge-tts script), chỉ lấy timing từ faster-whisper — KHÔNG bao giờ dùng text Whisper nghe nhầm làm caption (user bắt lỗi "lợi nhượng" thay vì "lợi nhuận").

1. **ASS màu là BGR (AABBGGRR), không phải RGB!** `&H00E8A33D` = xanh dương (nhìn như cyan), phải đảo thành `&H003DA3E8` mới là vàng gold. Dấu hiệu: highlight màu xanh lạ → đảo 2 byte cuối.
2. **Chia từ vào dòng theo INDEX, không match chuỗi:** `if w in row` (so sánh chuỗi) làm từ trùng ("AI", "và", "của") xuất hiện ở MỌI dòng → cả 3 dòng cùng hiển thị + cùng tô màu. User bắt: "tô màu nhiều dòng cùng lúc", "giây 16 vẫn 3 dòng". Fix: `split_indices()` trả về danh sách index liên tiếp, gán từ theo `idx_group`.
3. **Ép thời gian tuần tự không chồng:** `if row_start < prev_row_end: row_start = prev_row_end` — dòng sau bắt đầu ≥ dòng trước kết thúc. Verify cuối script: đếm overlaps giữa các Dialogue liên tiếp, phải = 0.
4. **MAX_CHARS ≤ 22 (không phải 30):** font 40 + 29 ký tự → libass tự wrap thành 2 dòng vật lý (WrapStyle 2 vẫn wrap khi quá rộng). Vision check từng giây 15.5/16/20 để bắt.

Script chuẩn (đã chạy OK): gom word theo câu (gap 0.4s) → map câu script vào khoảng thời gian theo tỷ lệ ký tự → word_times cộng dồn không chồng → split_indices → mỗi row 1 Dialogue `{\an5\pos(640,y)}` + `{\kfXX}` per word → render 2 pass với nền.

**Script sẵn dùng:** `scripts/build_word_ass.py <words.json> <script.txt> <out.ass>` — tự verify overlaps=0, tự đổi màu BGR đúng. Copy lên VPS chạy thẳng.

## Khi nào dùng
- Whisper thường (openai-whisper) cho timing lệch >20% khi hát tiếng Việt
- Cần nền ảnh từ video TV/tư liệu (nhưng phải bỏ logo/ticker)
- User yêu cầu "karaoke khớp nhạc", "lấy ảnh từ video này làm nền"

## Bước 1 — Cài WhisperX trên VPS (CPU-only)

```bash
# Trên VPS Ubuntu 2GB RAM:
# 1. Dọn disk + thêm swap (tránh OOM):
rm -rf /root/.cache
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile

# 2. Cài CPU torch ĐÚNG BẢN (whisperx cần torch~=2.8):
pip3.11 uninstall -y torch torchaudio nvidia-* triton 2>/dev/null
pip3.11 install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu

# 3. Cài whisperx --no-deps + core deps (tránh pyannote kéo cả rừng):
pip3.11 install whisperx --no-deps
pip3.11 install faster-whisper transformers librosa jiwer
pip3.11 install pyannote.audio einops torchmetrics lightning omegaconf nltk

# Kiểm tra:
python3.11 -c 'import whisperx; print("OK")'
```

**Pitfall:** cài `whisperx` đầy đủ → kéo pyannote-audio → torch~=2.8 khác bản → ABI lỗi + hết disk. Luôn `--no-deps` rồi cài tay.

## Bước 2 — Word-timing (script)

```python
import whisperx, torch
device = "cpu"; compute_type = "int8"
model = whisperx.load_model("medium", device, compute_type=compute_type)
audio = whisperx.load_audio("baihat.mp3")
result = model.transcribe(audio, language="vi")
model_a, metadata = whisperx.load_align_model(language_code="vi", device=device)
result = whisperx.align(result["segments"], model_a, metadata, audio, device)
# result["segments"][*]["words"] = [{word,start,end}]
```

- Model `medium` (~1.5GB) đủ cho CPU, `large-v3` sẽ OOM
- VPS 1 core: transcribe 4 phút nhạc mất ~5-10 phút
- Whisper nghe nhầm lời hát → **chỉ lấy timing, KHÔNG dùng text**

## Bước 3 — Map lời gốc vào timing WhisperX

WhisperX chỉ detect ~30-40% số từ (nhạc hát khó) → các đoạn trống dài. KHÔNG dùng thẳng words.json làm ASS (chữ chớp 0.2s rồi mất).

**Kinh nghiệm thực tế (bài 4 phút):** WhisperX chỉ bắt được **109 từ** — VAD tưởng giọng hát là "không phải speech" nên bỏ qua hầu hết. Multi-anchor mapping (match từng dòng vào từ WhisperX) chỉ sửa được **3-6/32 dòng** — KHÔNG đáng công. Đừng cố multi-anchor; làm theo cách dưới.

Cách đúng: dùng LRC lời gốc (32 câu) + shift toàn bộ theo mốc WhisperX đáng tin đầu tiên:

```python
# Shift LRC: tìm mốc WhisperX đầu tiên (thường 6-7s) rồi cộng vào mọi timestamp
# Ví dụ: shift +6.5s vào thangbay_final.lrc → thangbay_65.lrc
```

Rồi render bằng skill karaoke-video (karaoke_v4.py) — nó tự interpolate + hiện chữ liên tục.

**Kết quả kỳ vọng:** shift đều + mốc đầu → **~80% khớp** (chấp nhận được). Muốn 95%+ → user phải tự nghe sửa LRC hoặc báo đoạn lệch. WhisperX KHÔNG đạt được 90%+ cho tiếng Việt hát — đừng hứa quá mức.

## Bước 4 — Nền ảnh từ video TV (bỏ logo/ticker)

```bash
# Tải video + trích frame mỗi 4s:
yt-dlp -f "best[height<=720]" -o "tv.mp4" "URL"
ffmpeg -i tv.mp4 -vf "fps=1/4,scale=640:360" frames/frame_%03d.jpg
```

**Chọn frame:** ghép contact sheet (PIL) → vision_analyze → chọn frame có nội dung đẹp (nghĩa trang/nến/hoa), KHÔNG chọn MC/studio.

**Bỏ logo VTV + ticker:** crop 60% giữa ảnh (bỏ 20% mỗi cạnh):
```
crop=iw*0.60:ih*0.60
```
- crop 0.85/0.80/0.72/0.66 vẫn lọt logo góc dưới + ticker đáy → phải 0.60 mới sạch
- 0.60 giữ nguyên aspect (16:9) nên không méo

## Bước 5 — Ken Burns + crossfade nền

```python
# Mỗi clip: crop 0.60 → scale 1920:1080 → zoompan (zoom 1.0→1.20, pan trái/phải xen kẽ) → 1280x720
# Nối bằng xfade=transition=fade:duration=0.5:offset=i*(DUR-0.5)-0.5
# DUR = video_duration / số_clip
```

zoompan expression:
```
z='min(1.0+0.0009*on,1.20)'
x='(iw-iw/zoom)/2 + (iw/zoom)*0.06*on/300'   # pan phải
y='ih/2-(ih/zoom/2)'
```

**Pitfall:** zoompan không chấp nhận dấu phẩy trong `min()` nếu escape sai — dùng `'min(...)'` với nháy đơn bọc kỹ.

## Bước 6 — Burn ASS karaoke + audio

```bash
ffmpeg -y -i bg_final.mp4 -i baihat.mp3 \
  -vf "ass=karaoke_full.ass" \
  -c:v libx264 -preset ultrafast -crf 25 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest kv_final.mp4
```

**Pitfall ASS:** timestamp phải đúng `h:mm:ss.cc` (2 chữ số giây, VD `0:00:06.51`) — nếu viết `0:06.51` libass báo "Bad timestamp" và không render chữ (video vẫn ra nhưng trống, bitrate ~10kb/s là dấu hiệu).

## Bước 7 — Timer overlay để user review timing (quan trọng)

User không thể báo "đoạn nào lệch" nếu không thấy thời gian trên màn hình. Thêm đồng hồ phút:giây vào góc trước khi gửi bản review:

**PITFALL LỚN:** `ass` filter chặn `drawtext` đứng sau nó trong cùng `-vf` — chạy chung 1 lệnh thì drawtext không hiện (check frame cùng kích thước file = drawtext bị nuốt). **Phải render 2 pass:**

```bash
# Pass 1: burn timer vào background
printf 'drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text=%%{pts\\:hms}:x=w-tw-20:y=20:fontsize=36:fontcolor=yellow:box=1:boxcolor=black@0.6:boxborderw=8' > t2.txt
ffmpeg -y -i bg_final.mp4 -vf "$(cat t2.txt)" -c:v libx264 -preset ultrafast -crf 25 -pix_fmt yuv420p bg_timer.mp4

# Pass 2: burn karaoke ASS lên trên
ffmpeg -y -i bg_timer.mp4 -i baihat.mp3 -vf 'ass=karaoke_full.ass' \
  -c:v libx264 -preset ultrafast -crf 25 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest kv_review.mp4
```

**Pitfall drawtext:**
- Dùng font `DejaVuSans.ttf` (không phải `-Bold.ttf` — đường dẫn Bold lỗi im lặng, không báo)
- Escape `%{pts\:hms}` qua SSH rất đau — viết filter vào file bằng `printf` rồi `$(cat file)` thay vì lồng quotes
- Verify: extract frame → vision_analyze phải thấy đồng hồ vàng góc phải + chữ karaoke

User xem bản review có đồng hồ → báo "1:35 chữ sớm ~3s" → tôi shift riêng đoạn đó hoặc sửa LRC.

## Upload
```bash
curl -s -F "files[]=@kv_final.mp4" https://uguu.se/upload
```

## Verification
1. Extract frame giữa video → vision_analyze: phải thấy chữ karaoke + không có logo/ticker
2. Bitrate > 500kb/s = có nội dung; ~10kb/s = ASS lỗi
3. User review timing (kỳ vọng ~80% với WhisperX + shift) — gửi bản có timer overlay để user báo chính xác phút nào lệch

## Chi phí: $0 (edge-tts/Suno + ffmpeg + WhisperX local)
