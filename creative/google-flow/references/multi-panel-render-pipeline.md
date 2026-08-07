# Pipeline render video review nhiều panel (40 ảnh + 40 voice + nhạc nền)

Đã kiểm chứng 2026-08: kịch bản "Sát Thủ Số 1 Trùng Sinh" — 40 ảnh Flow (extension h2dev_flow, x1) + 40 voice edge-tts + nhạc horror → MP4 465s (7:45), 1280×720@30. Chạy lại thành công lần 2 với "Tam Quốc Diễn Nghĩa" (kịch bản do agent tự viết, nhân vật nhất quán xuyên 40 prompt) — pipeline lặp lại được.

## Chia sẻ video thành phẩm (uguu.se — user hay yêu cầu "gửi lên uguu")
Giới hạn uguu.se **128MB/file** — video render xong ~180-190MB → nén trước:
```bash
ffmpeg -y -i final.mp4 -c:v libx264 -preset medium -b:v 1600k -maxrate 1800k -bufsize 3M \
  -c:a aac -b:a 128k -movflags +faststart share.mp4   # ~92MB từ 180MB
curl -s -F "files[]=@share.mp4" https://uguu.se/upload   # JSON → files[0].url = https://d.uguu.se/<hash>.mp4
```
Link tải trực tiếp, không giới hạn lượt, tồn tại lâu. Giữ bản gốc chất lượng cao; kèm `MEDIA:` bản gốc qua Telegram nếu user muốn xem ngay.

**⚠️ uguu KHÔNG hỗ trợ range request giữa file (HTTP 416)** → player trực tuyến (browser/app) tải được ~2 phút buffer rồi DỪNG (user báo "xem được 2 phút thì đứng lại"). File KHÔNG hỏng (ffmpeg decode full 0 lỗi). Kiểm tra range: `curl -s -r 50000000-50001000 -o /dev/null -w '%{http_code}' <url>` — 206 = stream OK, 416 = hỏng. **Host thay thế hỗ trợ streaming tốt: catbox.moe** (giới hạn 200MB, range 206, `files.catbox.moe`):
```bash
curl -s -F "reqtype=fileupload" -F "fileToUpload=@share.mp4" https://catbox.moe/user/api.php   # → https://files.catbox.moe/<hash>.mp4
```

## Luồng tổng thể
1. Parse kịch bản → `prompts.txt` (40 dòng) + `thoai.txt` (40 dòng) — regex xem mục "Regex kịch bản" dưới.
2. Ảnh: extension h2dev_flow ở chế độ **x1** — 40 ảnh ≈ 35 phút, file `Downloads/<folder>/NNN_*.jfif` (1K 1376×768).
3. Voice: edge-tts — chạy **song song** với bước 2 (terminal vs Chrome không xung đột).
4. Render: 40 clip zoompan → concat (re-encode) → mix voice adelay + nhạc nền.

## Zoompan lẻ IN / chẵn OUT (đã chạy OK)
```bash
ffmpeg -loop 1 -i pXX.jpg -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,zoompan=z='EXPR':d=FRAMES:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720:fps=30" -t DUR -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p clipXX.mp4
```
- IN (panel lẻ): `z='min(zoom+RATE,1.15)'`
- OUT (panel chẵn): `z='max(1.0,1.15-RATE*on)'` — `on` = frame index của zoompan
- `RATE = 0.15 / FRAMES` (FRAMES = int(dur * 30)); scale lên 1920×1080 trước zoompan để zoom không rỗ pixel.

## Mix audio — 2 pitfall chí mạng (đều đã dính)
1. **apad + amix `duration=longest` + THIẾU `-shortest` → ffmpeg treo vô hạn**: mỗi voice có `apad` (silence vô hạn) kéo dài output mãi mãi; file mp4 phình to (190MB+), `moov atom not found` khi ffprobe, tiến trình không bao giờ kết thúc. **FIX: thêm `-shortest`** vào lệnh mix (cắt theo video).
2. **`-map 0:v` fail `matches no streams`** khi lệnh mix không đưa video làm input 0 — cấu trúc inputs: video = input 0, voice = 1..40, nhạc = 41. Filter voice: `[{i}:a]adelay={start_ms}|{start_ms},apad[v{i}]` (start_ms = giây tích lũy × 1000).

```bash
ffmpeg -y -i video_silent.mp4 -i voice/001.mp3 ... -i voice/040.mp3 -i music.m4a \
  -filter_complex "[1:a]adelay=0|0,apad[v1];...;[v1]...[v40]amix=inputs=40:duration=longest:normalize=0[voice];\
  [voice]afade=t=out:st=TOT-2.5:d=2.5,volume=1.6[va];\
  [41:a]aloop=loop=-1:size=2e9,atrim=0:TOT,volume=0.035,afade=t=in:st=0:d=2,afade=t=out:st=TOT-3:d=3[bg];\
  [va][bg]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" -shortest -c:v copy -c:a aac -b:a 192k final.mp4
```
Nhạc nền ngắn thì loop `aloop`; volume nhạc nền horror ~0.035 (3.5%) không át giọng đọc.

## edge-tts NoAudioReceived — CHẨN ĐOÁN ĐÚNG (tránh mất giờ)
Triệu chứng: `edge_tts.exceptions.NoAudioReceived: No audio was received`.
Lầm tưởng phổ biến nhất: "rate-limit Microsoft" → tăng delay/retry dài vô ích. Chẩn đoán 2 bước:
1. Test 1 request đơn lẻ (script riêng) → OK?
2. Test 2 request liên tiếp KHÔNG sleep → đều OK?
→ Cả 2 OK = **KHÔNG phải rate-limit → lỗi TEXT**: dòng delimiter (`---`), dòng trống, hoặc marker bị regex nuốt vào nội dung gửi cho edge-tts → fail ngay.
Fix: lọc dòng chỉ gồm ký tự gạch trước khi gửi:
```python
lines = [l.strip() for l in text.split("\n") if l.strip() and not set(l.strip()) <= set("-—")]
```
Giọng Việt còn tồn tại (2026-08): `vi-VN-NamMinhNeural` (male), `vi-VN-HoaiMyNeural` (female) — cả 2 hoạt động, không cần đổi giọng khi gặp lỗi.

Tham số batch TTS đã chạy OK (40 file, ~3 phút): `tries=4` retry với backoff `sleep(5*(a+1))` + `sleep(1.5)` giữa 2 file (lưới an toàn, dù test chứng minh không bị rate-limit khi text sạch); xóa file 0 byte trước khi gen lại (`os.remove` nếu `getsize < 5000`); ghi `durations.json` để tính `start[i]` tích lũy cho adelay — mỗi panel = `voice_dur + 1.5s`.

## Regex kịch bản (P1-P40 + THOẠI)
- Prompt: `### P(\d+) — PROMPT:\n(.*?)\n\n--- P\d+ — THOẠI` (re.S) — dừng trước marker thoại ✓.
- Thoại: `--- P(\d+) — THOẠI \(edge-tts\):\n(.*?)(?=\n### P\d+ — PROMPT|\n--- P\d+ — THOẠI|\Z)` (re.S) — **lookahead PHẢI chặn CẢ 2 loại marker**: chỉ chặn `--- P` thì thoại nuốt prompt kế tiếp; chỉ chặn `### P` thì nuốt marker `--- P` của thoại sau.
- File gốc kết thúc mỗi block thoại bằng dòng `---` → bị nuốt vào phần tử → lọc khi đọc (mục trên).
- Verify sau parse: `wc -l thoai.txt` ≈ số dòng thoại thực, KHÔNG được còn dòng `---`; nếu lệch nhiều là regex sai, sửa trước khi TTS.
