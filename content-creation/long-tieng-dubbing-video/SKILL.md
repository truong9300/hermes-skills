---
name: long-tieng-dubbing-video
description: Lồng tiếng đa nhân vật cho video truyện tranh kiểu Googirl.
---

# Video lồng tiếng đa nhân vật (kiểu Googirl Manga) — pipeline đã kiểm chứng

Clone format kênh Googirl 【公式漫画チャンネル】: manga kể chuyện có **hội thoại thật giữa các nhân vật** — mỗi nhân vật một giọng riêng (lồng tiếng), khác hẳn video 1 giọng kể.

**Giới hạn edge-tts VN chỉ có 2 giọng gốc** (vi-VN-HoaiMyNeural nữ, vi-VN-NamMinhNeural nam) → biến tấu rate/pitch thành nhiều giọng:
- THOẠI (narrator): NamMinh `-8%` / `-10Hz`
- Nữ chính dịu dàng: HoaiMy `-6%` / `-5Hz`
- Nữ phản diện the thé: HoaiMy `+12%` / `+15Hz`
- Nam trẻ hơi cao: NamMinh `+0%` / `+8Hz`
- Nam trầm ấm: NamMinh `-10%` / `-15Hz`
- Phụ (khán giả/học viên): HoaiMy `+10%` / `+10Hz` hoặc `+0%`/`+0Hz`

## Workflow (đã chạy: "Bạn Thân Cướp Người Yêu" 9:11, 90 dòng, 7 nhân vật)

### 1. Kịch bản lồng tiếng
```
### P1 — PROMPT:
<prompt anime manga panel...>

--- P1 — THOẠI:
THOẠI: <narrator line>
LAN: <nói thoại>
MAI: <nói thoại>
```
- Mỗi dòng thoại: `NHÂN_VẬT: text` — regex `^([A-ZÀ-ỸĂÂĐÊÔƠƯ][A-ZÀ-ỸĂÂĐÊÔƠƯ\s]*):\s*(.*)$`
- Dòng không match → mặc định THOẠI (narrator)
- Nhân vật cố định: mô tả nhân vật trong PROMPT giữ NGUYÊN mọi panel (nhất quán)

### 2. Parse — ⚠️ CẮT tại `### P` (bug đã trả giá)
- `re.split(r'--- P(\d+) — THOẠI:\n', text)` → content mỗi panel **NUỐT cả prompt kế tiếp** → phải:
  `content = content.split('\n### P')[0]`
- Thiếu bước này: 168 dòng sai thay vì 90 đúng (prompt bị đọc thành thoại)

### 3. TTS đa giọng (gen_tts.py)
- Mỗi dòng 1 file: `voice/p{panel}_l{line}.mp3`; skip file >5KB đã có; retry 4; sleep 0.8s
- `durations.json`: `{"panel": [dur_line1, dur_line2, ...]}` (ffprobe từng file)
- ⚠️ **edge-tts rate `"0%"` và pitch `"0Hz"` KHÔNG hợp lệ** (ValueError "Invalid rate/pitch") → phải `"+0%"` / `"+0Hz"` — regex yêu cầu dấu +/-

### 4. Render (build_review.py)
- Panel duration = `sum(lines)/1000 + PAD(1.2s)`; Ken Burns lẻ IN / chẵn OUT
- Mỗi line audio: `adelay={global_start_ms}|{global_start_ms}` (start = panel_start + line_offset)
- ⚠️ **amix giới hạn ~64 inputs** — 90+ dòng → chia nhóm: `amix(inputs=50)` thành nhiều nhóm rồi amix tổng
- ⚠️ Mix audio phải có video làm input 0 + `-map 0:v -map [a] -shortest` (thiếu `-shortest` → apad vô hạn treo)
- Nhạc nền: aloop + volume 0.035 + fade in/out; voice volume 1.7

### 5. Upload
- Nén `libx264 1600k -maxrate 1800k -bufsize 3M -movflags +faststart`
- catbox: `curl -s -F "reqtype=fileupload" -F "fileToUpload=@f.mp4" https://catbox.moe/user/api.php`

## Pitfalls
- Parse nuốt prompt kế tiếp (cắt `### P`)
- rate/pitch "0X" invalid (thêm dấu +)
- amix >64 inputs (chia nhóm 50)
- Thiếu `-shortest` → treo vô hạn
- Ảnh Flow hết credit → Nano Banana 2 Lite (chip model)
- Extension h2dev_flow cần tab Flow ACTIVE

## File mẫu (C:\Users\BAO\ban-than\)
- `ban_than_scenario.txt` (40 panel lồng tiếng), `parse.py`, `gen_tts.py`, `build_review.py`, `lines.json`, `durations.json`, `voice/pXX_lYY.mp3`
- Kết quả: https://files.catbox.moe/h94vb3.mp4 (9:11, 720p)
