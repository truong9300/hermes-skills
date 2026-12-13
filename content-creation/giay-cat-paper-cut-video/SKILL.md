---
name: giay-cat-paper-cut-video
description: Làm video giấy cắt 2.5D parallax — bản gốc ffmpeg zoompan một giọng kể, bản cải tiến v2 giọng riêng từng nhân vật, chuyển động giấy treo, phụ đề thẻ giấy, SFX/nhạc cao trào, render PIL 1920x1080, kèm luật thoại bình dân viết lời không giống AI.
---

# Video giấy cắt (paper-cut) 2.5D parallax — pipeline đã kiểm chứng

Hai mức pipeline trong cùng skill: **bản gốc** (mục dưới đây — ffmpeg zoompan,
một giọng kể, 1280x720, nhanh nhẹ) và **bản cải tiến v2** (mục cuối file —
giọng riêng từng nhân vật, chuyển động giấy treo, phụ đề thẻ giấy, SFX + nhạc
cao trào, render PIL 1920x1080). Truyện ngắn/nhanh dùng bản gốc; phim truyện
cổ tích cần thoại từng nhân vật dùng v2.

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

---

# Bản cải tiến v2 — giọng riêng nhân vật + giấy treo + phụ đề thẻ giấy

Đã kiểm chứng: **"Tấm Cám" v2 — 84,23s, 1920x1080, 30fps, 35,8 MB**, 6 cảnh
x 3 lớp, 18 ảnh Flow Nano Banana 2.1 (0 credit/ảnh), 12 đoạn thoại 5 giọng.
Bản v1 cùng truyện theo pipeline gốc ở trên: 74,03s, 1280x720, 7,1 MB, một
giọng kể. V2 dùng lại nguyên tắc 4 lớp + flood-fill của bản gốc, thay khâu
giọng/render/âm thanh. Nhân vật là mảnh giấy nguyên khối: **không cử động
tay/miệng riêng được** — chuyển động đến từ bob/sway cả mảnh + parallax +
hạt bay.

## Cấu trúc project

```
<project>/
  scenario.txt            kịch bản + prompts (xem examples/)
  img/01.jfif ...         ảnh gốc: mỗi cảnh 3 ảnh, thứ tự NỀN, NV, TIỀN CẢNH
                          (cảnh i 0-based: nền=3i+1, NV=3i+2, tiền=3i+3)
  v2/
    make_voices.py        (copy từ scripts/ của skill này)
    render_v2.py          (copy từ scripts/ của skill này)
    voices.json           (tùy chọn: cấu hình giọng + thoại, xem examples/)
    img/NN.png            PNG NV + tiền cảnh đã tách nền + làm sạch trắng
    voice/meta.json + sNN_<speaker>.mp3
    timeline.json         render tự ghi
  output/<ten-phim>.mp4
```

Phụ thuộc: Python 3 + Pillow + numpy + edge-tts, ffmpeg/ffprobe, font Noto
Sans Bold/Regular + DejaVu Serif Bold (đường dẫn font ở đầu `render_v2.py`,
sửa nếu máy khác). Không cần numpy/scipy cho tách nền (BFS thuần Python).

## Workflow

### 1. Kịch bản + prompts khóa nhân vật

- `scenario.txt`: mỗi cảnh 4 dòng `--- NỀN i:`, `--- NV i:`, `--- TIỀN CẢNH i:`,
  `--- THOẠI i:` (mẫu đầy đủ: `examples/scenario-tam-cam.txt`).
- Prompt prefix giấy cắt Việt Nam cổ:
  `Vietnamese ancient village paper-cut style, layered paper art, flat vector paper style, no text, wide 16:9`
  - Nền: thêm `empty scene no people, no characters`.
  - NV + tiền cảnh: **BẮT BUỘC** thêm `isolated on plain pure white background`.
- **Khóa nhân vật**: lặp nguyên văn mô tả mỗi nhân vật trong mọi prompt có mặt
  (tuổi, tóc, trang phục, màu áo/yếm) + biểu cảm riêng từng cảnh, mặt biểu cảm
  rõ, mắt to. Ví dụ Tấm: "kind 17-year-old girl, long straight black hair tied
  low, large expressive eyes, worn brown ao tu than over faded red yem".
- Tiền cảnh chọn thứ ôm đáy khung (sen/cỏ/hoa) hoặc treo đỉnh (đèn lồng/cờ);
  tránh che mặt nhân vật.

### 2. Sinh ảnh Flow Nano Banana (chế độ Hình ảnh)

- ⚠️ Flow **mặc định ở chế độ Video** — phải chuyển sang chế độ **Hình ảnh**
  (Nano Banana, 16:9, x1) trước khi tạo, không là ra video tốn credit.
- Kiểm chứng 2026-12-13: chế độ Hình ảnh hiển thị **0 tín dụng/ảnh**, sinh
  18 ảnh không trừ credit; ~60s/ảnh khi driver ổn định. Vẫn test 1 ảnh trước
  khi chạy cả loạt (chế độ, quota, nền trắng sạch, chất giấy cắt).
- Đường đã chạy: web Flow qua cầu BrowserMCP trên Chrome VPS đã đăng nhập;
  tải ảnh bằng lệnh `download` của bridge rồi scp về máy (curl trực tiếp chỉ
  ra trang login). Extension h2dev_flow của skill cũ cũng dùng được (tab Flow
  phải ACTIVE).
- ⚠️ **Kiểm MD5 từng ảnh tải về**: trang Flow có URL ảnh trùng lặp, chọn nhầm
  URL là tải lại ảnh cũ (Tấm Cám từng trùng ảnh 13–18, phát hiện bằng MD5,
  tải lại đúng ảnh mới, không phải sinh lại). Đủ N ảnh = đủ N MD5 khác nhau.
- Đặt tên `01.jfif`… theo thứ tự NỀN/NV/TIỀN từng cảnh vào `img/`.

### 3. Tách nền flood-fill + làm sạch trắng bao kín

- **Flood-fill BFS từ biên** (`scripts/cut_boundary.py`, threshold 235, feather
  GaussianBlur 1.0): chỉ xóa pixel trắng KẾT NỐI với biên; giữ trắng bên trong
  (hoa văn giấy cắt) → mảnh giấy ĐẶC. ⚠️ Threshold đơn giản xóa mọi pixel
  trắng làm LỖ THỦNG xuyên đối tượng.
  ```
  python cut_boundary.py img 2,3,5,6,8,9,11,12,14,15,17,18   # NV+TIỀN 6 cảnh
  ```
- Copy PNG sang `v2/img/` rồi **xóa mảng trắng bao kín lớn**
  (`scripts/clean_white.py`): thành phần trắng liên thông không chạm biên,
  lớn hơn **1.800px** thì xóa alpha; hoa văn trắng nhỏ giữ nguyên. Mảng này
  nằm giữa chân nhân vật/giữa lá/giữa đèn lồng, để nguyên sẽ thành mảng giấy
  trắng thô, tiền cảnh đèn lồng còn che cả cảnh. Tấm Cám v2 đã xóa: tiền cảnh
  cảnh 6: 45.290px, NV cảnh 5: 14.108px, tiền cảnh đèn lồng: 10.703px,
  NV cảnh 1: 5.904px.
  - ⚠️ Chạy **chọn lọc từng file + soi lại bằng mắt**. Nhân vật áo trắng
    (Ông Bụt) có mảng trắng thật lớn — KHÔNG chạy lên file đó, sẽ thủng áo.
    Mảng trắng nhỏ dưới ngưỡng giữ lại là đúng (xóa nữa nguy cơ thủng).
- Soi từng PNG trên nền màu tương phản: không thủng, không viền trắng thô,
  không mất chi tiết, mặt nguyên vẹn.

### 4. Giọng riêng từng nhân vật (edge-tts)

`scripts/make_voices.py` — cắt thoại thành đoạn kể + đoạn thoại riêng, mỗi
đoạn một giọng; tự kiểm duration + mean volume từng đoạn (assert không câm).
Cấu hình bằng `VOICES`/`SEGS` trong script hoặc file `voices.json` cùng thư
mục (mẫu: `examples/voices-tam-cam.json`). Bảng thông số đã dùng thật:

| Vai | Giọng | rate | pitch | Tính chất |
|---|---|---|---|---|
| Người kể | vi-VN-NamMinhNeural | -8% | -10Hz | cổ trang (đúng skill cũ) |
| Nữ hiền (Tấm) | vi-VN-HoaiMyNeural | -8% | +5Hz | nhẹ, chậm |
| Nữ đanh (Cám) | vi-VN-HoaiMyNeural | +10% | +38Hz | cao, nhanh, đanh rõ |
| Ông lão/Bụt | vi-VN-NamMinhNeural | -18% | -35Hz | trầm, chậm |
| Vua/trai trẻ | vi-VN-NamMinhNeural | -2% | +15Hz | sáng, nhanh hơn người kể |

- ⚠️ rate/pitch **bắt buộc có dấu**: `"+0%"`/`"+0Hz"` mới hợp lệ, `"0%"` lỗi.
- Giới hạn thật: edge-tts tiếng Việt chỉ có 2 giọng nền (NamMinh/HoaiMy) —
  hai nhân vật nữ cùng giọng HoaiMy, phân biệt bằng pitch/rate nghe khác rõ
  nhưng vẫn nhận ra cùng một giọng nền.
- Kết quả: `voice/sNN_<speaker>.mp3` + `voice/meta.json` (đường dẫn tương đối).

### 5. Render v2 (`scripts/render_v2.py`, PIL từng frame → pipe ffmpeg)

Đặt script trong `<project>/v2/`, sửa **khối CONFIG ở đầu file** cho truyện mới:
`TITLE_TEXT/TITLE_SUB/END_TEXT/END_SUB/OUTPUT_NAME`, `SCENE_EFFECTS`,
`PARTICLES`, `SFX_WATER/BIRDS/BELLS/DRUMS`, `LABEL_COLOR`. Số cảnh tự suy từ
`meta.json`; layout mặc định + `LAYOUT_OVERRIDE` từng cảnh khi cần.

Chuyển động đã có sẵn:
- **Giấy treo**: lớp NV bob sin biên độ 7px chu kỳ 2,6s + sway xoay ±0,45°
  quanh tâm đáy chu kỳ 3,4s; tiền cảnh bob riêng; lượng tử hóa thời gian
  **stop-motion 10fps** cho cảm giác giấy thật.
- **Parallax**: NV trôi phải, tiền cảnh trôi trái nhanh hơn; nền 6 kiểu
  zoom vào/ra + pan xoay vòng theo cảnh (không cảnh nào giống hệt cảnh trước).
- **Hiệu ứng cảnh** (`SCENE_EFFECTS`): `glow_fade` = nhân vật hiện dần 2,2s +
  hào quang vàng nhấp nháy (thần tiên); `jump_fg` = tiền cảnh nhảy nhịp 1,7s
  (cá bống); `sway_fg_top` = tiền cảnh treo đỉnh đung đưa quanh đỉnh + tự hạ
  bão hòa còn 68%/alpha 92% để nhân vật nổi (đèn lồng hội).
- **Hạt bay theo cảnh**: `petal` cánh hoa, `leaf` lá, `spark` hạt sáng vàng,
  `bubble` bong bóng, `confetti` — vẽ code, alpha thấp, không che mặt.
- **Phụ đề thẻ giấy xé** dán băng dính ở đáy + **chip tên người nói** màu riêng
  (thoại), chữ Noto Sans Bold, tối đa 2 dòng, fade in/out theo đoạn thoại,
  giữ khoảng cách rõ khỏi mọi khuôn mặt, không tràn khung.
- **Thẻ mở đầu/kết** giấy xé trên nền cảnh đầu/cuối làm tối (2,6s/2,4s, zoom
  chậm), **crossfade 0,5s** giữa các cảnh thay cắt cứng.
- Timeline tự tính: duration cảnh = 0,7s lead + tổng thoại + 0,45s gap giữa
  đoạn + 1,7s tail; ghi `timeline.json` (mẫu: `examples/timeline-tam-cam.json`).

Âm thanh (tổng hợp hoàn toàn bằng code, không cần file nhạc ngoài):
- **Nhạc ngũ cung** pad + pluck, cường độ tăng cao trào 2 cảnh cuối.
- **SFX theo cảnh**: nước ao/giếng (noise lọc thấp vỗ nhịp), chim hót (chirp),
  chuông gió (cảnh thần tiên), trống hội (cảnh hội), chuông điểm đoạn cuối.
- **Ducking**: nhạc+SFX giảm 62% khi có thoại (envelope từ sóng thoại).
- **Chuẩn hóa**: mean ≈ -19dB, peak dưới -1,3dB (Tấm Cám v2 đo mean -19,0dB,
  max -2,7dB). Thoại nhân vật khuếch đại 1,25x, người kể 1,12x.

Xuất hình: **1920x1080, 30fps, libx264 crf 21** — render PIL từng frame
~7 phút cho phim 84s, file ~35,8 MB (nặng do 1080p + hạt bay + stop-motion).
Muốn nhẹ/nhanh: hạ `W,H` xuống 1280x720 (layout/phụ đề đang tính theo
1920x1080 nên phải co giãn các hằng số layout tương ứng) hoặc nén lại crf cao
hơn sau render.

### 6. QC bắt buộc trước khi giao

1. `ffprobe`: duration/resolution/fps/codec đúng dự kiến.
2. Trích frame thẻ mở đầu + giữa mỗi cảnh, **tự xem từng frame**: lớp giấy
   tách sạch, không mảng trắng thô, mặt không bị tiền cảnh/phụ đề che, phụ đề
   không tràn, không chữ rác trong ảnh AI, không frame trắng.
3. **Đo chuyển động**: diff 2 frame cách nhau ~0,85s trong một cảnh — phải có
   tỉ lệ pixel thay đổi rõ (Tấm Cám cảnh 4: 59,6%), chứng minh không phải
   ảnh tĩnh.
4. `ffmpeg volumedetect`: mean khoảng -18 đến -20dB, max dưới -1dB; kiểm từng
   file voice có tiếng (make_voices đã assert duration > 0,8s, mean > -45dB).
5. Cảnh hội/đông chi tiết: soi riêng mặt nhân vật chính có nổi rõ không;
   chưa rõ thì hạ bão hòa tiền cảnh thêm hoặc thu nhỏ lớp tiền cảnh.

## Pitfalls (đã trả giá thật)

- **Flow mặc định chế độ Video** → quên chuyển Hình ảnh là sinh video tốn
  credit. Test 1 ảnh trước cả loạt.
- **URL ảnh Flow trùng lặp** → tải trùng ảnh cũ mà không biết. Kiểm MD5 đủ
  số ảnh khác nhau trước khi tách nền.
- **Trắng bao kín tiền cảnh che cả cảnh** (đèn lồng cảnh hội): flood-fill từ
  biên không xóa được vì mảng trắng bị bao kín hoàn toàn → bắt buộc bước
  `clean_white.py` chọn lọc.
- **Chạy clean_white lên nhân vật áo trắng** → thủng áo. Chỉ chạy file đã soi.
- **Cảnh hội quá đông/rực** → mặt nhân vật chìm. Hạ bão hòa tiền cảnh 68% +
  alpha 92% (`sway_fg_top` tự làm), vẫn đông thì giảm kích thước lớp tiền cảnh.
- **edge-tts rate/pitch thiếu dấu** (`"0%"`) → lỗi. Luôn `"+0%"`/`"+0Hz"`.
  Lần gọi đầu có thể timeout mạng — script tự retry 4 lần.
- **File 1080p nặng** (35,8 MB/84s): hạt bay + stop-motion ăn bitrate. Đăng
  mạng xã hội thì nén thêm; giữ bản gốc 1080p làm master.
- **Ảnh NV chứa sẵn bậc thang/cổng** (Flow tự thêm bối cảnh vào lớp nhân vật)
  → lớp NV trông như mảnh diorama. Chấp nhận được nếu không che mặt; muốn
  sạch thì prompt nhấn "full body characters only, no stairs, no gate".
- Tên file Flow có dấu phẩy/space → xử lý bằng Python glob, đừng vòng for bash.
- Extension sinh ảnh hàng loạt chỉ chạy khi tab Flow ACTIVE (skill cũ).

## Giới hạn nói thẳng

- Nhân vật mảnh giấy nguyên khối: không cử động tay/miệng/mắt riêng.
- Hai nhân vật cùng giới tính dùng chung một giọng nền edge-tts, chỉ khác
  pitch/rate.
- Chất lượng phụ thuộc ảnh Flow: khóa nhân vật bằng mô tả lặp nguyên văn chỉ
  giữ được trang phục/tóc, khuôn mặt vẫn có thể lệch nhẹ giữa các cảnh.

## Luật thoại bình dân — viết lời không giống AI (nghiên cứu format Hiên Nhà 199x, 2026-12-13)

Nguồn nghiên cứu: video "Cây Khế Chắn Long Mạch & Cái Kết Nghẹn Lòng" của kênh
Hiên Nhà 199x (https://youtu.be/UkPtqiWF4Io), dài 20:26, kiểm tra 2026-12-13,
khoảng 405 nghìn lượt xem sau 9 ngày; phân tích phụ đề tự động khoảng 2.850
từ, ~140 từ/phút, 78 lượt đổi người nói, cộng frame trích 8 mốc. Đây là phân
tích format để học cách viết, **không sao chép kịch bản của kênh**.

### Cấu trúc format kể chuyện

1. **Mở đầu bằng câu thoại độc nhất của nhân vật xấu** ngay những giây đầu:
   không giới thiệu nhân vật, không lời dẫn — một câu nói phũ ném thẳng vào
   khán giả, gây tò mò "sao lại nói thế?".
2. **Quay ngược thời gian:** lời dẫn ngắn đặt mốc (xóm, năm) và nói rõ câu
   nói ấy bắt nguồn từ "mấy ngày trước đó". Khán giả xem để chờ câu độc lặp
   lại trong ngữ cảnh đầy đủ — đó là **điểm bùng nổ** cảm xúc của phim.
3. **Giới thiệu nhân vật bằng chi tiết đời sống, không bằng tính từ:** hoàn
   cảnh kể qua vật cụ thể (tiền tuất, quả trứng gà luộc, vạch đo chiều cao
   khắc trên thân cây). Mỗi nhân vật có một "vật neo" lặp lại suốt phim
   (cây khế, xưởng xát gạo, võng đay; với Tấm Cám: giỏ tép, cá bống, giày
   thêu, quả thị).
4. **Thoại gánh câu chuyện, lời dẫn chỉ nối cảnh:** lời dẫn xuất hiện ở đầu
   cảnh để nhảy thời gian/địa điểm, phần còn lại nhân vật tự nói.
5. **Khoảng lặng hình ảnh 10-25 giây giữa các nhịp:** cảnh làng, insert cận
   cảnh tay/chân/vật (tay bốc gạo, dép tổ ong, rổ khế) — nhạc và tiếng động
   làng quê lấp đầy, không thoại liên tục. Với phim ngắn giấy cắt, rút xuống
   5-10 giây/cảnh insert (giỏ tép, giày thêu, quả thị).
6. **Kết ấm bằng sinh hoạt nhỏ, không giảng đạo:** hối hận thể hiện bằng hành
   động (mắc võng, hái khế, mời nước chè), bài học nhân quả để kết quả tự
   nói. Lời kêu gọi đăng ký kênh để cuối, giọng nhẹ.

### Bảy luật thoại

Đếm trên phụ đề video nghiên cứu: "bác" 42 lần, "cháu" 29, "bà" 26, "anh"
21, "con" 21, "chú" 16; tiểu từ "ơi" 12, "đấy" 15, "ạ" 10, "nhé/nhá", "hả",
"thôi" rải khắp. Từ đó:

1. **Xưng hô theo vai vế làng trong mọi câu** (bác/cháu/bà/anh/chú/con) —
   dấu hiệu mạnh nhất. Gần như không gọi tên riêng, không đại từ trung tính.
   AI viết "ông ấy nói với anh ta", người làng nói "bác nói cháu nghe này".
2. **Cảm xúc đi qua vật cụ thể.** Thương cháu = cho quả trứng gà bảo mẹ
   luộc; nhớ người đã khuất = vạch đo chiều cao trên thân cây; tham = nhắc
   tiền nằm mốc trong rương. **Cấm tính từ trừu tượng** kiểu "rất yêu
   thương", "tham lam ích kỷ", "vô cùng đau khổ" — thay bằng việc tay chân
   và đồ vật nhìn thấy được.
3. **Tiểu từ cuối câu + câu cụt:** ơi, ạ, đấy, nhé, nhá, hả, à, thôi; câu
   ngắt giữa chừng, lặp lại, tự sửa. Viết theo cụm hơi thở 5-10 từ, nghỉ,
   cụm tiếp — TTS đọc mới tự nhiên, không đều đều như đọc văn.
4. **Thành ngữ/khẩu ngữ dân gian dùng thưa:** tối đa 1 câu cửa miệng mỗi
   cảnh (kiểu ăn cháo đá bát, phí của trời, cạch mặt). Dày quá thành sáo,
   thưa mới thật.
5. **Người xấu tính lợi ích thành tiếng, người tốt nói việc nhỏ.** Nhân vật
   phản diện tính toán tiền bạc thành lời, không tự nhận mình xấu; nhân vật
   tốt ít triết lý, chỉ nhường nhịn và làm. Bài học không ai đọc lên.
6. **Con số và mốc cụ thể:** năm, số tiền, số ngày, cân gạo, chỉ vàng. Chi
   tiết đo đếm được làm chuyện có thật; tránh "nhiều năm trước", "một số
   tiền lớn".
7. **Lời dẫn ngắn, giọng kể chuyện làng:** người kể chỉ nối cảnh, thỉnh
   thoảng một câu nhận xét mộc, không tóm tắt cảm xúc thay khán giả.

### Bảng xưng hô gợi ý theo quan hệ

| Quan hệ | Người dưới gọi / xưng | Người trên gọi / xưng |
|---|---|---|
| Ông bà — cháu | ông/bà — cháu/con | cháu/con — ông/bà |
| Bác/chú/cô/dì — cháu | bác/chú/cô/dì — cháu | cháu — bác/chú/cô/dì |
| Anh/chị — em | anh/chị — em | em — anh/chị |
| Cha mẹ — con | bố/mẹ (u, thầy tùy vùng) — con | con — bố/mẹ |
| Mẹ kế — con chồng | mẹ/dì — con (gượng, xa cách khi ác) | con/Tấm (gọi tên, sai bảo) — mẹ/dì tự xưng "tao" lúc độc |
| Vợ chồng quê xưa | mình/anh — em; lúc giận gọi tên | mình/em — anh |
| Vua — dân | bệ hạ/hoàng thượng — con/dân (cổ tích: "con" cho gần) | con/ngươi — ta |
| Thần tiên/Bụt — người | ông/Bụt — con | con — ông/ta (mộc, gần gũi) |
| Hàng xóm ngang vai | bác/anh/chị + tên — em/cháu tùy tuổi | gọi vai vế, tránh "bạn/tôi" |

Danh sách tiểu từ rải cuối câu: **ơi, ạ, đấy, nhé, nhá, hả, à, thôi, chứ,
nào, đi, rồi, mà, cơ, vậy, thế**. Mỗi câu thoại tối đa 1-2 tiểu từ; câu nào
cũng có là thành diễn.

### Ví dụ đối chiếu — viết lại thoại Tấm Cám

- Cám (đanh, tính toán): "Chị Tấm ơi, đầu chị lấm hết rồi kìa. Hụp xuống gội
  cho sạch đi, về nhà mẹ lại mắng cho bây giờ."
- Tấm (khóc, câu cụt): "Giỏ của chị đâu rồi? Em lấy hết tép của chị à... Chị
  mò từ sáng tới giờ, mới được có ngần ấy thôi mà."
- Ông Bụt (mộc, việc cụ thể): "Nín đi con. Trong giỏ còn con cá bống đấy.
  Đem về thả xuống giếng, trưa nào cũng mang cơm ra cho nó ăn. Đừng nói với
  ai, nghe chưa?"
- Tấm bên giếng: "Bống ơi, lên ăn cơm này. Cơm vàng cơm bạc nhà ta, chớ ăn
  cơm hẩm cháo hoa nhà người."
- Người kể nối cảnh hội: "Đêm ấy làng mở hội. Tấm được áo đẹp, được giày
  thêu, đi qua cầu thì rơi mất một chiếc lúc nào không biết."
- Vua (ngắn, thật): "Giày của ai đây? ... Chân ai đi vừa chiếc giày này, ta
  rước về làm vợ."
- Mẹ kế (sững sờ, khẩu ngữ): "Ơ hay... Con Tấm đấy à? Sao nó lại ở đây?"

Câu văn viết phải tránh (bản v2 từng dùng): "Mời nàng về cung cùng ta",
"vô tình đánh rơi một chiếc giày thêu", "ngỡ ngàng nhìn theo" — thay bằng
lời nói miệng, xưng hô rõ vai, vật cụ thể.

### Checklist tự kiểm trước khi thu giọng

- [ ] Mỗi câu thoại đã có xưng hô theo vai vế chưa? Còn câu nào gọi tên
      riêng/đại từ trung tính không cần thiết?
- [ ] Mỗi cảnh có ít nhất một vật cụ thể (giỏ, giày, quả thị, bát cơm) để
      cảm xúc bám vào chưa?
- [ ] Tiểu từ cuối câu có rải đều mà không dày quá 1-2/câu?
- [ ] Còn tính từ trừu tượng nào ("rất yêu thương", "tham lam", "đau khổ")
      chưa thay bằng hành động/vật?
- [ ] Thành ngữ có quá 1 câu/cảnh không?
- [ ] Có con số/mốc cụ thể (ngày, cân, tiền, năm) ở chỗ cần thật chưa?
- [ ] Câu nào dài quá một hơi thở (hơn ~12 từ không ngắt) thì cắt cụm.
- [ ] Lời dẫn có đang tóm tắt cảm xúc thay khán giả không? Cắt bớt.
- [ ] Đọc to lên: nghe như người làng nói chuyện, hay như văn viết? Câu nào
      "văn" thì viết lại bằng lời miệng.

## File trong skill

- `scripts/cut_boundary.py` — tách nền flood-fill từ biên.
- `scripts/clean_white.py` — xóa mảng trắng bao kín lớn >1.800px (chọn lọc).
- `scripts/make_voices.py` — giọng riêng từng nhân vật + kiểm từng đoạn.
- `scripts/render_v2.py` — render PIL 1920x1080 + nhạc/SFX/ducking/phụ đề.
- `examples/scenario-tam-cam.txt` — kịch bản + prompts 6 cảnh Tấm Cám.
- `examples/voices-tam-cam.json` — mẫu cấu hình giọng (rút gọn 2 đoạn).
- `examples/timeline-tam-cam.json` — timeline thật của phim Tấm Cám v2.

Không có `audio_only.py`: bản đó chỉ là `render_v2.py` cắt bỏ phần render
frame để dựng lại audio — trùng lặp, không đóng gói. Muốn dựng lại audio,
chạy lại `render_v2.py` (audio sinh trước frame, ghi `v2/audio_v2.wav`).
