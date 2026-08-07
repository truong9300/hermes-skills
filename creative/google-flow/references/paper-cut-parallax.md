# Video giấy cắt parallax 2.5D (paper-cut thời Đường) — pipeline chi tiết

Nguồn cảm hứng: TikTok "Học lỏm AI" (28.8K views) phân tích tác giả **季白羽 @vbjby3** trên X — video giấy cắt thời Đường dựng bằng **Codex + Remotion**. User duyệt "Thử 1 video 2 phút" (2026-08-07) → đã viết xong kịch bản 5 cảnh + 15 prompts + TTS, đang chờ sinh ảnh (bị gián đoạn do user dùng máy).

## Công thức gốc (từ video)

```
Codex (điều phối) → Imagegen (ảnh) → Python (tách lớp) → F5-TTS (giọng) → Remotion (chuyển động) → FFmpeg (kiểm tra)
```

**Bí quyết cốt lõi — 4 LỚP parallax** (mỗi lớp 1 PNG trong suốt độc lập):
| Lớp | Nội dung | Chuyển động |
|---|---|---|
| 1 | Nền + kiến trúc | CHẬM nhất (scale nhỏ) |
| 2 | Nhân vật chính | đổi vị trí/scale độc lập |
| 3 | Nhân vật phụ | đổi vị trí/scale độc lập |
| 4 | Tiền cảnh (hoa, rèm, đèn) | NHANH nhất (scale lớn, vụt qua) |

→ Tốc độ zoom/pan khác nhau giữa các lớp tạo cảm giác chiều sâu giấy cắt 2.5D.

## Thay thế bằng pipeline $0 của user

| Bước gốc | Thay bằng |
|---|---|
| Imagegen | Google Flow (Nano Banana 2 / Lite) — prompt nền trơn |
| Python tách lớp | PIL threshold nền TRẮNG (nhanh, không cần model) — rembg fallback nếu nền lẫn màu |
| F5-TTS | edge-tts vi-VN-NamMinhNeural (-8%/-10Hz) kể chuyện cổ trang |
| Remotion | ffmpeg: zoompan từng lớp khác tốc độ + overlay theo thứ tự |
| FFmpeg | FFmpeg (mix giọng + nhạc cổ trang) |

## Kịch bản format (5 cảnh ~2 phút, đã kiểm chứng parse)

```
### CẢNH 1 — Trường An hoàng hôn (25s):
--- NỀN 1:
<prompt nền — phong cách giấy cắt, NO characters, NO text, wide 16:9>
--- NV 1:
<prompt nhân vật — paper-cut style, isolated on plain pure WHITE background, full body>
--- TIỀN CẢNH 1:
<prompt vật — isolated on plain pure white background>
--- THOẠI 1:
<đoạn kể ~50-60 từ ≈ 20-25s>
```

- Prompt mỗi lớp đều mở đầu `Chinese Tang dynasty paper-cut style` (hoặc style phù hợp chủ đề) — nền thêm `layered paper art`, `flat vector paper style`; nhân vật thêm `flat paper art silhouette with intricate cutout patterns`, màu đồng nhất (`solid warm red color`).
- **Nhân vật/tiền cảnh NHẤT ĐỊNH trên nền trắng tinh** (`plain pure white background`) để PIL tách được bằng threshold — Flow vẽ nền xám nhạt thì tăng ngưỡng/feather hoặc dùng rembg.

## Tách nền nhanh (PIL — nền trơn)

```python
from PIL import Image
im = Image.open('nv1.jpg').convert('RGBA')
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if r > 245 and g > 245 and b > 245:
            px[x, y] = (255, 255, 255, 0)  # nền trắng → trong suốt
```
(Numpy vector hóa nhanh hơn; rembg `pip install rembg` khi nền không thuần.)

## Render parallax (ffmpeg — mỗi cảnh) — ĐÃ KIỂM CHỨNG 2026-08 (video 88.8s hoàn chỉnh)

- Nền: `zoompan` scale 1.0→1.08 chậm (vd 0.0003/frame), giữ tâm.
- Nhân vật: zoompan nhanh hơn (1.05→1.15) + `x='...'` dịch ngang nhẹ.
- Tiền cảnh: zoompan nhanh nhất (1.1→1.3) + dịch ngang nhiều hơn.
- Overlay theo thứ tự: nền → nhân vật → tiền cảnh (`[bg][nv]overlay=...[fg]overlay=...`), tiền cảnh lệch ra mép để tạo khung.
- 5 clip cảnh → concat → mix giọng (adelay theo cảnh) + nhạc cổ (đã có `epic_music.m4a` = "Cinematic Epic Orchestral with Traditional Chinese Fusion" — hợp cổ trang) → `-shortest`.

Công thức overlay 3 lớp đã chạy OK (đầu ra 1:29 — giọng đọc ngắn hơn ước tính ~20-25s/cảnh; muốn đủ 2 phút thì viết thoại dài hơn):

```bash
# MỖI CẢNH (3 input: nền jfif + NV png alpha + TIỀN png alpha)
[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,\
zoompan=z='min(zoom+0.0011,1.07)':d=<frames>:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720:fps=30[bg];\
[1:v]format=rgba,scale=540:-1[nv0];\
[2:v]format=rgba,scale=820:-1[fg0];\
[bg][nv0]overlay=x='80+<k1>*t/<frames>':y='H-430'[bg2];\
[bg2][fg0]overlay=x='W-760-<k2>*t/<frames>':y='H-620'[out]
```

**⚠️ PITFALL ffmpeg: filtergraph có named output phải `-map "[out]"`** — thiếu → `Filter 'overlay:default' has output 0 (out) unconnected: Error binding filtergraph inputs/outputs` và ffmpeg vẫn TẠO file 0 byte. Script có `if os.path.exists(clip): continue` sẽ skip file rỗng đó → **luôn `rm -f render/clip*.mp4` trước khi render lại** (không tin file tồn tại = đã render xong).

- Render mỗi clip ~24s×30fps zoompan ≈ 60-90s (5 clip ~6-8 phút tổng) — chạy background.
- Tách nền: PIL threshold >235 + `GaussianBlur(1.2)` trên alpha để viền mượt — ảnh Flow vẽ nền trắng tinh thì đủ tốt, không cần rembg.

## Tải video TikTok làm tài liệu tham khảo (yt-dlp CHẾT trên TikTok)

yt-dlp fail: `Unable to extract universal data for rehydration` (challenge cookie); `--cookies-from-browser chrome` fail: `Could not copy Chrome cookie database` (Chrome đang chạy, DB lock). **TikWM API hoạt động không cần login**:

```bash
curl -s "https://www.tikwm.com/api/?url=<tiktok-url>" -H "User-Agent: Mozilla/5.0" | python -c "import sys,json; print(json.load(sys.stdin)['data']['play'])"
curl -s -H "User-Agent: Mozilla/5.0" -o ref.mp4 "<play-url>"
```

Rồi `ffmpeg -ss <t> -i ref.mp4 -frames:v 1 frame.jpg` trích frame gửi user xem phong cách (vision phụ vẫn lỗi 404 — gửi MEDIA cho user tự xem). Đếm scene/audio: `ffprobe ... silencedetect` (13 khoảng lặng = 13 đoạn thoại trong video 85s mẫu).

## Trạng thái dự án giấy cắt (2026-08-07, ✅ HOÀN THÀNH)

- `C:\Users\BAO\giay-cat\`: `scenario.txt` (5 cảnh: Trường An → vườn mận → biên ải → đêm trăng → hoa đăng), `prompts.txt`, `thoai.txt`, `voice/c1-c5.mp3`, `epic_music.m4a`, `img/01-15` (5 nền + 5 NV + 5 tiền cảnh; NV/tiền cảnh = PNG alpha), `build_giaycat.py` (đã fix `-map [out]`), **`giay_cat_2phut.mp4` (88.8s, 720p)** → catbox `files.catbox.moe/1bedhw.mp4`.
- 15 ảnh sinh bằng chip **Nano Banana 2 Lite** sau khi bản thường hết credit — style đồng bộ.

## ⚠️ Chrome restart recovery (dính 2026-08 — mở lại Chrome để chạy batch giấy cắt)

- **Không chạy `chrome.exe` foreground trong terminal** — lệnh bị timeout kill cả Chrome. Mở detached: `cmd //c start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "<url>"` (chrome.exe có thể ở `C:\Program Files\` thay vì `(x86)`).
- Chrome mở kèm bubble **"Chrome didn't shut down correctly"** → click nút **Restore** (phiên cũ), hoặc đóng bubble rồi tự gõ URL project.
- Verify Chrome chạy bằng `powershell -Command "Get-Process chrome | Select Id"` — **`tasklist | grep -i chrome` có thể BỎ SÓT** (grep -ic trả 0 dù Chrome đang chạy).
- Sau restart: extension side panel mở lại nhưng **ô "Thư mục con" GIỮ GIÁ TRỊ CŨ** (vd vẫn `ban-than` dù định chạy folder mới `giay-cat`) → batch chạy bình thường nhưng ảnh về **Downloads/<folder CŨ>/** — tên file lẫn lộn với batch cũ (cùng prefix số 001-015). Phân biệt bằng **mtime** (`find ... -newermt`) hoặc prefix nội dung prompt (vd `Chinese-Tang-dynasty-paper-cut-*`). Pre-flight: click ô folder → Ctrl+A → gõ lại tên đúng trước khi Bắt đầu.
- Pre-flight khác vẫn giữ: tab Flow phải là project ĐÚNG (chip model `Nano Banana 2 Lite crop_16_9 x1` cạnh prompt box) + tab ACTIVE.
