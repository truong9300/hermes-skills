# Chạy WhisperX word-timing trên VPS CPU (không cần Colab)

Thay thế `colab_lyric_word_timing.ipynb` khi không có Google Colab — chạy thẳng trên VPS
(LowendViet 2GB/19GB đã kiểm chứng). Cùng output: `words.json`, `words.csv`, `words.srt`, `karaoke.ass`.

## Cài đặt (thứ tự bắt buộc — tránh hết disk / sai ABI)

```bash
# 1. Xóa nvidia CUDA packages (VPS không có GPU — chúng tốn 2.7GB, gây hết disk)
pip3.11 uninstall -y nvidia-cublas-cu13 nvidia-cuda-cupti-cu13 nvidia-cuda-nvrtc-cu13 \
  nvidia-cuda-runtime-cu13 nvidia-cudnn-cu13 nvidia-cufft-cu13 nvidia-curand-cu13 \
  nvidia-cusolver-cu13 nvidia-cusparse-cu13 nvidia-nccl-cu13 nvidia-nvjitlink-cu13 \
  nvidia-nvtx-cu13 triton
rm -rf /usr/local/lib/python3.11/dist-packages/nvidia

# 2. Torch CPU phải khớp version whisperx yêu cầu (torch~=2.8) + torchaudio cùng version
pip3.11 install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu

# 3. whisperx --no-deps (tránh kéo pyannote-audio + cả rừng dependencies làm hết disk)
pip3.11 install whisperx --no-deps
pip3.11 install faster-whisper transformers librosa jiwer

# 4. pyannote.audio đầy đủ (whisperx import nó ở module-level — thiếu là crash ngay)
pip3.11 install pyannote.audio omegaconf nltk
```

**OOM trên VPS 2GB:** thêm swap trước khi chạy (model medium cần ~2-3GB):
```bash
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
```
Dùng `WHISPER_MODEL="medium"` (large-v3 sẽ OOM/swap-tràn trên 2GB). int8 compute trên CPU.

## Script chạy (lõi — dựa trên notebook Colab)

```python
import whisperx, torch, json, csv, os
device = "cuda" if torch.cuda.is_available() else "cpu"
compute_type = "float16" if device == "cuda" else "int8"
# initial_prompt = lời bài hát đã biết (KNOWN_LYRICS[:800]) giúp Whisper đoán đúng từ khó
model = whisperx.load_model("medium", device, compute_type=compute_type, asr_options={"initial_prompt": lyrics[:800]})
audio = whisperx.load_audio(path)
result = model.transcribe(audio, language="vi")
model_a, metadata = whisperx.load_align_model(language_code="vi", device=device)
result = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)
# words = [{"word","start","end"} for seg in result["segments"] for w in seg.get("words",[])]
```

## PITFALLS (đã đốt thời gian — đọc trước khi chạy)

1. **ASS timestamp format là `h:mm:ss.cc`** — thiếu field giây (`0:06.51` thay vì `0:00:06.51`)
   → libass log "Bad timestamp" và **KHÔNG render chữ gì cả**, video ra toàn nền trơn.
   Công thức: `f"{h}:{m:02d}:{s:05.2f}"` với h = int(t//3600).
2. **WhisperX chỉ detect được ~100 từ cho bài hát tiếng Việt 4 phút** (VAD bỏ sót nhiều chỗ hát).
   Burn thẳng `karaoke.ass` từ words.json → chữ **nhảy chớp rồi mất** (dòng duration 0.2s) và
   20-30s trống trơn. KHÔNG dùng thẳng — phải map sang lời gốc (xem dưới).
3. Whisper nghe nhạc dạo thành chữ (false positive, ví dụ từ đầu tiên ở 6.5s là nhạc cụ).
   Chỉ tin các anchor rõ ràng, không tin toàn bộ.
4. Whisper nghe sai lời tiếng Việt hát (~36% đúng từ) — timing thì dùng được, **text thì không**.

## Kỹ thuật chính: anchor-mapping lời gốc → ~80% khớp (đã user chốt)

Whisper timing thô cho karaoke tiếng Việt: ~20% khớp. Chỉ shift offset: ~40%. WhisperX + map:
~80%. Các bước:

1. Chạy WhisperX → `words.json` (anchor thật từng từ).
2. Chuẩn hoá từ (`unicodedata.normalize("NFC")` + strip dấu câu) cả 2 phía.
3. **Greedy forward match**: mỗi dòng lời gốc → tìm token WhisperX sớm nhất chưa consume mà
   trùng bất kỳ từ nào trong dòng → start của dòng = start token đó.
4. Dòng không match → **nội suy tuyến tính** giữa anchor trước/sau theo index.
5. Xuất LRC 32 câu đầy đủ → render bằng karaoke_video.py (tự pacing, chữ hiện liên tục).

Kết quả: mọi dòng đều có timing, không chớp, khớp ~80%. 20% còn lại chỉnh tay từng đoạn
hoặc chấp nhận (user đã chấp nhận bản 80% cho "Tháng Bảy Gọi Tên Người").

## Kiểm chứng nhanh (trước khi render full)

```bash
ffmpeg -y -ss 30 -i out.mp4 -frames:v 1 check.png   # xem có chữ không (dung lượng >10KB = có nội dung)
```
4KB PNG = frame trơn → ASS chưa render (kiểm tra timestamp format trước tiên).
