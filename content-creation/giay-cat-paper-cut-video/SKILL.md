---
name: giay-cat-paper-cut-video
description: Làm video giấy cắt 2.5D parallax kiểu TikTok Trung Quốc.
---

# Video giấy cắt (paper-cut) 2.5D parallax — pipeline đã kiểm chứng

Clone kỹ thuật video TikTok "giấy cắt thời Đường" (tác giả 季白羽: Codex + Remotion). Bản thay thế: **Flow (Nano Banana 2 Lite) + Python flood-fill + edge-tts + ffmpeg zoompan overlay**.

## Nguyên tắc cốt lõi (4 lớp)
1. **Nền/kiến trúc**: chuyển động CHẬM nhất (zoom nhỏ)
2. **Nhân vật chính**: PNG độc lập (trôi phải dần)
3. **Nhân vật phụ**: PNG độc lập
4. **Tiền cảnh** (hoa, đèn lồng, hạc): chuyển động NHANH nhất (trôi trái)

→ Mỗi lớp đổi vị trí/scale độc lập = hiệu ứng giấy cắt parallax.

## Workflow (đã chạy thành công: "Lời Hẹn Hoa Mận" 1:29)

### 1. Kịch bản + prompts
- File `scenario.txt`: 5 cảnh, mỗi cảnh: `--- NỀN i:` (cảnh nền), `--- NV i:` (nhân vật, **"isolated on plain pure white background"** — BẮT BUỘC), `--- TIỀN CẢNH i:` (hoa/cò/đèn, nền trắng), `--- THOẠI i:` (tiếng Việt)
- Prompt prefix: `Chinese Tang dynasty paper-cut style background/character, layered paper art, flat vector paper style, no text, wide 16:9`
- Parse: regex `--- (NỀN|NV|TIỀN CẢNH) \d+:\n(.*?)(?=\n--- |\Z)` → prompts.txt; `--- THOẠI \d+:\n(.*?)(?=\n### |\Z)` → thoai.txt

### 2. Sinh ảnh qua extension h2dev_flow
- Flow project: `https://labs.google/fx/vi/tools/flow/project/104812ec-f945-4934-8317-7ec44db4caa9` (tab Flow phải ACTIVE — extension KHÔNG chạy khi tab nền!)
- Model: chip "🍌 Nano Banana 2 Lite crop_16_9 x1" (bản thường hết credit free — Lite vẫn chạy)
- Dán prompts (clip → click textarea → Ctrl+A → Ctrl+V), folder name, Bắt đầu
- ~35s/ảnh; 15 ảnh ≈ 9 phút. Queue hiện "x/15 xong" + nút "Dừng" = đang chạy

### 3. Tách nền — FLOOD-FILL TỪ BIÊN (quan trọng!)
- ⚠️ Threshold đơn giản (xóa mọi pixel trắng) làm LỖ THỦNG bên trong đối tượng bị xuyên thấu → xấu
- **Flood-fill BFS từ viền ảnh**: chỉ xóa pixel trắng KẾT NỐI với biên (nền thật); giữ trắng bên trong (hoa văn giấy cắt) → mảnh giấy ĐẶC
- Code: `cut_boundary.py` (PIL + collections.deque, threshold 235, feather GaussianBlur 1.0)
- Không cần numpy/scipy (BFS thuần Python ~10s/ảnh)

### 4. TTS + nhạc
- edge-tts: `vi-VN-NamMinhNeural, rate="-8%", pitch="-10Hz"` (giọng kể cổ trang)
- ⚠️ edge-tts rate "0%" và pitch "0Hz" KHÔNG hợp lệ → phải `"+0%"` / `"+0Hz"`
- Nhạc: `epic_music.m4a` ("Cinematic Epic Orchestral with Traditional Chinese Fusion" — đã tải), volume 0.05

### 5. Render parallax (build_giaycat.py)
Mỗi cảnh (3 input: nền jfif + NV png + TIỀN png):
```
[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,zoompan=z='min(zoom+0.0011,1.07)':d=FRAMES:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720:fps=30[bg];
[1:v]format=rgba,scale=540:-1[nv0];
[2:v]format=rgba,scale=820:-1[fg0];
[bg][nv0]overlay=x='80+{0.35*F}*t/{F}':y='H-430'[bg2];
[bg2][fg0]overlay=x='W-760-{0.5*F}*t/{F}':y='H-620'[out]
```
- ⚠️ BẮT BUỘC `-map "[out]"` sau `-filter_complex` — thiếu → "output unconnected" lỗi
- Duration cảnh = voice + 2.5s pad; voice adelay tích lũy; nhạc aloop + volume 0.05 + fade
- zoompan ~1.5 phút/clip (5 clip ≈ 8 phút)
- Cuối: concat + mix + `-shortest`

### 6. Upload
- Nén: `libx264 1600k -maxrate 1800k -bufsize 3M -movflags +faststart`
- **catbox.moe** (streaming 206 OK): `curl -s -F "reqtype=fileupload" -F "fileToUpload=@file.mp4" https://catbox.moe/user/api.php`

## Pitfalls (đã trả giá)
- **ffmpeg Windows không nhận MSYS path** `/c/Users/...` → dùng `C:/Users/...` hoặc cd + tên tương đối
- **Tên file Flow có dấu phẩy/space** → vòng for bash tách sai → xử lý qua Python (glob + getmtime)
- **Chrome restart → folder field extension giữ giá trị CŨ** (vd "ban-than") → ảnh mới rơi vào folder cũ → tách bằng `find -newermt` hoặc lọc tên (prefix "Chinese-...paper-cut")
- **Chrome bị kill khi chạy foreground + timeout** → mở bằng `cmd //c start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" URL` (detached)
- **Extension chỉ chạy khi tab Flow ACTIVE** — user xem YouTube là batch chết âm thầm
- **Nano Banana 2 hết credit** (thông báo "Không thành công — hết hạn mức") → đổi chip sang **Lite**
- Zoompan overlay layer: input PNG phải `format=rgba` trước scale
- File clip lỗi 0 byte → xóa clips trước khi build lại

## File mẫu (thư mục C:\Users\BAO\giay-cat\)
- `scenario.txt` (5 cảnh Lời Hẹn Hoa Mận), `cut_boundary.py`, `build_giaycat.py`, `img/01-15` (nền/NV/TIỀN), `voice/c1-5.mp3`, `giay_cat_2phut.mp4`
- Kết quả: https://files.catbox.moe/tllehd.mp4 (V2 flood-fill, 1:29)
