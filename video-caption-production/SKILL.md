---
name: video-caption-production
description: 'Dựng video từ voice + hình ảnh/clip bằng ffmpeg (Ken Burns, dissolve giữa chương, nhạc nền tự động duck theo giọng nói) và lấy mốc thời gian từng từ (word-level timestamp) từ 1 file mp3 để làm phụ đề karaoke/word-highlight kiểu Shorts/TikTok. Dùng skill này khi người dùng muốn: ghép danh sách audio+hình theo manifest CSV thành video hoàn chỉnh khớp đúng thời lượng giọng đọc, burn caption cấp-scene hoặc karaoke từng từ, đồng bộ nhạc nền (sidechain ducking), hoặc lấy start/end của từng từ trong voiceover/lyric mp3 (WhisperX transcribe + wav2vec2 forced-alignment trên Colab). Trigger: "ghép video từ ảnh và audio", "dựng video ffmpeg", "burn caption", "phụ đề karaoke", "word-level timestamp", "lấy timing lyric", "sync voice với hình ảnh", "manifest video", "colab lyric timing". KHÔNG dùng cho chọn ngách, viết kịch bản, SEO/thumbnail hay chiến lược kênh — các việc đó thuộc skill `youtube-ai-faceless-channel` (và với Bible Explainer: `script-bible-explainer`, `image-bible-explainer`, `thumbnail-bible-explainer`).'
---

# Video & Caption Production

Skill hậu kỳ (post-production) cho kênh YouTube AI faceless: nhận **voice đã có sẵn** (TTS) +
**hình ảnh/clip đã tạo sẵn**, rồi (1) ghép thành video hoàn chỉnh đúng thời lượng, và/hoặc (2) lấy
mốc thời gian từng từ trong voice để burn phụ đề kiểu highlight-theo-từ.

Không viết kịch bản, không tạo ảnh/voice — chỉ xử lý khâu **lắp ráp cuối cùng**. Việc tạo nội dung
gốc (script, prompt ảnh/voice AI) thuộc skill `youtube-ai-faceless-channel`
(`references/03-production-prompts.md`).

## 2 công cụ trong skill này

| File | Vai trò |
|---|---|
| `sync_video.py` | Ghép ảnh/clip + audio theo manifest CSV → video mp4, tự tính timeline theo độ dài audio thật, dissolve giữa chương, nhạc nền auto-duck, burn caption cấp-scene |
| `colab_lyric_word_timing.ipynb` | Chạy trên Google Colab: đọc 1 file mp3 (voice/lyric) → xuất mốc thời gian **từng từ** (JSON/CSV/SRT) + file `.ass` karaoke highlight-từng-từ |

Yêu cầu `sync_video.py`: ffmpeg + ffprobe trong PATH, Python 3.8+, không cần thư viện ngoài.
Yêu cầu notebook: chạy trên Google Colab (khuyến nghị runtime GPU), tự cài whisperx. **Không cần Colab — chạy được trên CPU VPS** (xem "Quy trình B'" dưới).

## Quy trình A — Ghép video từ manifest (không cần word-timing)

```bash
python3 sync_video.py init-manifest manifest.csv --scenes 10
# Điền visual_file/audio_file thật cho từng dòng, caption_text nếu muốn caption cấp-scene
python3 sync_video.py build manifest.csv output/final.mp4 \
    --captions --music background.mp3
```

Manifest CSV bắt buộc các cột: `scene,visual_type,visual_file,audio_file,effect,transition,caption_text`.
`transition=dissolve` **chỉ** đặt ở scene mở đầu 1 chương mới, còn lại để `cut` — dùng dissolve tràn
lan sẽ làm video rối. `caption_text` để trống = scene đó không có caption.

## Quy trình B — Lấy word-timing để làm caption karaoke

1. Mở `colab_lyric_word_timing.ipynb` trên Google Colab (Runtime → GPU).
2. Upload file mp3 voice, chọn `LANGUAGE` (`vi`/`en`), tuỳ chọn dán sẵn kịch bản vào `KNOWN_LYRICS`
   để Whisper đoán đúng tên riêng/từ khó hơn.
3. Chạy hết notebook → tải về `words.json`, `words.csv`, `words.srt`, `karaoke.ass`.
4. Dùng `karaoke.ass` để burn trực tiếp lên video đã ghép ở Quy trình A:

   ```bash
   ffmpeg -y -i output/final.mp4 -vf "ass=karaoke.ass" -c:a copy output/final_karaoke.mp4
   ```

   (Cùng cơ chế `burn_captions()` mà `sync_video.py` dùng cho caption cấp-scene — chỉ khác file
   `.ass` là karaoke word-by-word thay vì 1 caption/scene.)

### Quy trình B' — Chạy WhisperX trên CPU VPS (không Colab, đã kiểm chứng)

⚠️ KHÔNG dùng `--no-deps`: whisperx import `pyannote.audio` ở module level (`whisperx/vads/pyannote.py`) nên thiếu pyannote fail ngay `ModuleNotFoundError: No module named 'pyannote'`. Trình tự verified trên LowendViet (CPU-only, disk eo hẹp):

```bash
# a) Xóa CUDA packages vô dụng trên VPS không GPU (nvidia-* ~2.7GB + triton)
pip3.11 uninstall -y torch torchaudio triton
rm -rf /usr/local/lib/python3.11/dist-packages/nvidia

# b) torch/torchaudio CPU BẢN ĐÚNG — whisperx yêu cầu torch~=2.8.0.
#    Bản 2.13 + torchaudio 2.11 → ABI mismatch (libnvrtc.so.13 missing, _torchaudio.abi3.so load error)
pip3.11 install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu

# c) Cài whisperx BÌNH THƯỜNG (kéo pyannote-audio đầy đủ — nó cần torch 2.8 đã có)
pip3.11 install whisperx faster-whisper transformers librosa jiwer
# Thiếu gì thêm cứ chạy tới đâu bù tới đó: omegaconf, nltk, lightning, einops, torchmetrics
```

Chạy tương đương notebook (tóm tắt — **đầy đủ pitfalls + kỹ thuật anchor-mapping lời gốc đạt ~80% khớp**: xem `references/whisperx-cpu-vps.md`):
```python
import whisperx, torch
model = whisperx.load_model("medium", "cpu", compute_type="int8",
                            asr_options={"initial_prompt": KNOWN_LYRICS[:800]})
audio = whisperx.load_audio(AUDIO_PATH)
result = model.transcribe(audio, language="vi")
model_a, metadata = whisperx.load_align_model(language_code="vi", device="cpu")
result = whisperx.align(result["segments"], model_a, metadata, audio, "cpu")
# result[seg]["words"] → [{"word","start","end"}] → words.json / karaoke.ass ({\kfXX} per word)
```
- VPS CPU: dùng model `medium` + `int8`, KHÔNG large-v3 (quá chậm)
- align model tiếng Việt ~1.2GB tải 1 lần từ HF hub
- `KNOWN_LYRICS` (lời gốc) vào `initial_prompt` giúp Whisper đoán đúng tên riêng/từ khó
- VPS disk thấp: xóa `nvidia-*` packages (2.7GB vô dụng trên máy không GPU) trước khi cài

## Ranh giới với skill khác

- Chọn ngách, viết script, SEO, roadmap kiếm tiền → `youtube-ai-faceless-channel`.
- Script/ảnh/thumbnail Bible Explainer theo house-style riêng → `script-bible-explainer`,
  `image-bible-explainer`, `thumbnail-bible-explainer`.
- Skill này chỉ nhận input đã có sẵn (voice, hình, script) và xuất ra video/phụ đề cuối cùng.

## Cài vào Claude

```bash
git clone https://github.com/<user>/youtube-faceless-2026.git
mkdir -p ~/.claude/skills/video-caption-production
cp -r youtube-faceless-2026/tools/SKILL.md \
      youtube-faceless-2026/tools/sync_video.py \
      youtube-faceless-2026/tools/colab_lyric_word_timing.ipynb \
      ~/.claude/skills/video-caption-production/
```
