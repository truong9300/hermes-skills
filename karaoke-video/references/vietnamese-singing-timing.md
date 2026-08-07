# Tiếng Việt hát: Whisper timing + giữ lời gốc (workflow đã kiểm chứng)

Whisper (cả `faster-whisper` lẫn `openai-whisper`) transcribe nhạc Việt **rất tệ**:
- Text bị sai nhiều: "Tháng bảy về, mưa giăng trên đồi vắng" → "Tháng bây về mưa răng trên đôi vắng"
- Match với lời gốc chỉ ~36%
- Nhưng **timing tương đối dùng được** (nhịp 7-8s/dòng, thứ tự câu đúng)

## Quy tắc vàng
**KHÔNG bao giờ burn transcript của Whisper vào video.** Chỉ lấy timestamp, ghép với lời gốc của user:

```python
# 1. Whisper chạy ra segments với start time
# 2. Lấy [mm:ss.xx] từ segments
# 3. Ghép với từng dòng lời gốc (theo thứ tự)
# 4. Ghi ra .lrc: "[mm:ss.xx]" + dòng lời đúng
```

## Intro nhạc — dòng đầu tiên sai
- Whisper thường đặt dòng đầu ở `[00:00.00]` nhưng nhạc có intro ~13-15s
- Fix: shift toàn bộ timestamp +13s (hoặc dùng `--intro 13` cho auto-paced, hoặc `--offset +13` cho LRC đã timed)
- User feedback thực tế: "nhạc dạo khoảng 2 câu thì mới trùng chữ" → cần shift dương đủ lớn

## PITFALL: offset dương làm cụt đuôi video
Khi LRC đã timed đầy đủ, `--offset +2.5` đẩy dòng cuối ra sau hết audio → ffmpeg `-shortest` cắt video ngắn lại (vd 258s → 232s).
→ Với LRC đã timed, **sửa timestamp trong file LRC** (shift bằng script) thay vì dùng `--offset`.

## Nâng cấp: WhisperX + wav2vec2 forced-alignment (chính xác hơn nhiều)

`video-caption-production` skill có notebook Colab dùng **WhisperX** (Whisper + wav2vec2 forced alignment) — căn chính xác tới **từng từ**, tốt hơn hẳn openai-whisper cho tiếng Việt hát. Chạy được trên VPS, không cần Colab:

```bash
# 1. CPU torch (CUDA packages vô dụng trên VPS không GPU — nvidia-* ~2.7GB, xóa để lấy disk)
pip3.11 uninstall -y torch  # nếu đã có bản CUDA
pip3.11 install torch --index-url https://download.pytorch.org/whl/cpu

# 2. whisperx: ĐỪNG dùng --no-deps — whisperx import pyannote.audio ở module level
#    (whisperx/vads/pyannote.py) nên thiếu pyannote fail ngay: ModuleNotFoundError: No module named 'pyannote'
#    Trình tự verified trên LowendViet (CPU-only, disk eo hẹp):
#    a) Xóa CUDA packages trước: nvidia-* ~2.7GB + triton vô dụng trên VPS không GPU
pip3.11 uninstall -y torch torchaudio triton
rm -rf /usr/local/lib/python3.11/dist-packages/nvidia
#    b) Cài torch/torchaudio CPU BẢN ĐÚNG — whisperx yêu cầu torch~=2.8.0.
#       Bản 2.13 + torchaudio 2.11 → ABI mismatch (libnvrtc.so.13 missing, _torchaudio.abi3.so load error)
pip3.11 install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
#    c) Giờ cài whisperx bình thường (kéo pyannote-audio đầy đủ — nó cần torch 2.8 đã có)
pip3.11 install whisperx faster-whisper transformers librosa jiwer
#    d) Cảnh báo "libnvrtc.so.13: cannot open" khi import torchcodec = VÔ HẠI trên CPU (thử CUDA rồi fallback)
```

Lưu ý:
- CPU: dùng `medium` (không phải large-v3) — cân bằng tốc độ/chính xác; compute_type `int8`
- align model tiếng Việt (~1.2GB) tải 1 lần qua HF hub
- Lời gốc đưa vào `initial_prompt` để Whisper đoán đúng tên riêng

## PITFALL: OOM trên VPS 2GB RAM (exit code 137 = SIGKILL)
whisper `medium` + torch + pyannote vượt RAM → bị kill giữa chừng. Fix:
```bash
# Model download đầy disk trước: ~/.cache (HF hub) có thể 5.6GB → xóa trước
rm -rf ~/.cache
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
```
Luôn chạy transcribe trong background (`timeout 3000 ... &` + notify) — CPU transcribe 4-5 phút nhạc mất 10-30 phút.

Script chạy (tóm tắt `video-caption-production/colab_lyric_word_timing.ipynb`):
```python
import whisperx, torch
model = whisperx.load_model("medium", "cpu", compute_type="int8", asr_options={"initial_prompt": KNOWN_LYRICS[:800]})
audio = whisperx.load_audio(AUDIO_PATH)
result = model.transcribe(audio, language="vi")
model_a, metadata = whisperx.load_align_model(language_code="vi", device="cpu")
result = whisperx.align(result["segments"], model_a, metadata, audio, "cpu")
# result[seg]["words"] → [{"word","start","end"}] → words.json / karaoke.ass ({\kfXX} per word)
```

## PITFALL: WhisperX words rất thưa → "chữ nhảy chớp rồi mất"
WhisperX trên bài hát Việt 4 phút chỉ detect được **~100-110 từ** (VAD bỏ sót nhiều chỗ hát / nhạc cụ).
Burn thẳng `karaoke.ass` từ words.json → mỗi Dialogue chỉ kéo dài 0.2-0.5s, giữa các line gap 20-30s
trống → video trông như "chữ chớp rồi mất". **KHÔNG burn words.json trực tiếp.**

## Kỹ thuật chính: anchor-mapping lời gốc → đạt ~80% khớp (user đã chốt)
Thay vì burn words thưa, dùng timing WhisperX làm **mốc neo (anchors)** để gán cho 32 câu lời gốc:

```python
# 1. Chuẩn hoá từ cả 2 phía (NFC + strip dấu câu)
def norm(w):
    w = unicodedata.normalize("NFC", w).lower()
    return re.sub(r"[^\wà-ỹ]+", "", w, flags=re.UNICODE)

# 2. Greedy forward match: mỗi dòng lời gốc → token WhisperX sớm nhất chưa consumed
#    mà trùng bất kỳ từ nào trong dòng → start dòng = start token đó
# 3. Dòng không match → nội suy tuyến tính giữa anchor trước/sau theo index
# 4. Xuất LRC đầy đủ (32 câu) → render bằng karaoke_video.py (tự pacing, chữ hiện liên tục)
```
Kết quả: mọi dòng đều có timing, không chớp, khớp ~80%. 20% còn lại chỉnh tay từng đoạn hoặc
chấp nhận. So sánh độ khớp thực tế: auto-pacing ~20% → Whisper + offset ~40% → WhisperX + anchor-map ~80%.
File `map_lyrics.py` mẫu đầy đủ: `/root/karaoke/map_lyrics.py` (LowendViet).

## Cài đặt
- `openai-whisper` kéo theo torch (~2GB+) — VPS disk thấp dễ fail. `faster-whisper` nhẹ hơn nhiều.
- Trên LowendViet: `pip3.11 install openai-whisper` ok khi disk > 5GB trống; chạy model `small` (461MB checkpoint).

## PITFALL: ASS timestamp format — "Bad timestamp" = màn hình trống
Khi tự build file `.ass` (không qua `karaoke_video.py`), timestamp của `Dialogue:` line **bắt buộc 3 trường** `h:mm:ss.cc`:
- ❌ `0:06.51` → libass log `Bad timestamp`, không render gì → video chạy nhưng **trắng trơn** (bitrate ~4-10 kb/s)
- ✅ `0:00:06.51` → render đúng

```python
def ass_ts(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"   # → "0:00:06.51"
```
(f-string `{m:02d}:{s:05.2f}` cho ra `6.51` sai — thiếu trường giờ.)

## PITFALL: xác minh ASS đã render TRƯỚC khi giao video
Bitrate thấp = nghi ngờ ASS không burn. Cách check nhanh:
```bash
ffmpeg -y -ss 30.5 -i out.mp4 -frames:v 1 check.png
ls -la check.png
# 4-5KB  = frame trơn (ASS không render — check timestamp format, font, escape \)
# 50KB+  = có chữ (render OK)
```
Pick thời điểm `-ss` nằm GIỮA một Dialogue line (đừng chọn khoảng gap giữa 2 line — sẽ trông như "trống" dù ASS đúng). Escape trong ASS dùng `\` đơn (vd `{\an5\pos(640,360)}`), không phải `\\`.

## Render trên VPS 1-core
- Video 4-5 phút render ~5-10 phút với `--preset ultrafast` — luôn chạy `timeout 300+` hoặc background, đừng timeout 60s.
- Check xong bằng `ffprobe -show_entries format=duration` — file chưa ghi moov atom = đang encode, đừng tưởng treo.
