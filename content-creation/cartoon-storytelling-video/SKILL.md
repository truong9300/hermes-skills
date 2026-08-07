---
name: cartoon-storytelling-video
description: "Làm video kể chuyện bằng nhân vật cartoon 2D flat (kiểu kênh KIẾN THỨC THÚ VỊ): Cairo vẽ nhân vật + animation (bob/tay vung/chớp mắt/lip-sync/walk) + speech bubble + nền theo loại + edge-tts giọng Việt hài hước + faster-whisper word timing. Logo thương hiệu: FLUX vẽ đầu hổ chính diện → cắt chroma (user đã duyệt FLUX cho logo). 100% $0 ngoài logo. Dùng khi user muốn 'video vẽ chuyển động', 'nhân vật hoạt hình kể chuyện', 'cartoon 2D flat', kiểu KIẾN THỨC THÚ VỊ / GÓC NHÌN THẾ GIỚI."
---

# Cartoon Storytelling Video — Nhân vật 2D flat kể chuyện

Pipeline tự vẽ nhân vật cartoon + hoạt hình + thoại, 100% local. Khớp phong cách các kênh VN kiểu "KIẾN THỨC THÚ VỊ": flat 2D, outline đen, màu tươi, speech bubble, caption vàng đáy màn hình.

## Script (đã chạy trên VPS: /root/cartoon/cartoon_pipeline.py)

```bash
# Demo 3 cảnh đã test OK (13s):
python3.11 cartoon_pipeline.py script.txt --out out
# => edge-tts voice.wav -> faster-whisper words.json -> render frame-by-frame -> final.mp4
```

**Định dạng script.txt** — mỗi cảnh 1 khối (chars = `id:x:scale[:walk_amp:walk_speed]`):
```
SCENE: bg=room | chars=nam:640:3.45:120:1.0 | emotion=angry | speech=Chữ trong bong bóng thoại
Dòng này là caption karaoke vàng phía đáy (cũng là text edge-tts đọc)
```

| Tham số SCENE | Giá trị |
|:--------------|:--------|
| `bg` | `room` (phòng) / `city` (thành phố) / `night` (đêm sao) / `money` (tiền + chart) / `chart` (bar chart 5 năm) |
| `chars` | `id:x:scale` cách nhau dấu phẩy. x = tọa độ ngang (300–900), **scale mặc định 3.45** (user chốt "MC to gấp 3" — nhân vật nhỏ quá user chê). Có thể thêm `:walk_amp:walk_speed` để nhân vật đi qua lại (vd `nam:640:3.0:120:1.0` = đi ±120px, tốc độ 1.0) |
| `emotion` | `neutral` / `happy` / `sad` / `angry` (lông mày + miệng đổi theo) |
| `speech` | Text bong bóng thoại trên đầu nhân vật đầu tiên |

**5 nhân vật mẫu:** `nam` (áo đỏ) / `nu` (áo xanh, kính) / `gia` (râu, hói) / `tre` (áo vàng, tóc dựng) / `mc` (áo tím, cà vạt). Mỗi nhân vật: màu áo + tóc + da + kiểu tóc + phụ kiện riêng — sửa trong dict `CHARACTERS`.

## Animation có sẵn (tự động theo thời gian + word timing)

- **Bob**: cả người lắc `sin(t*2.2)*4px`
- **Tay vung + chân**: `sin(t*3.0)*0.35` (tay trái/phải ngược pha)
- **Đi qua lại (walk)** — user: "MC đi ngang qua lại đỡ nhàm chán" ✅: thêm `:walk_amp:walk_speed` vào chars spec (vd `nam:640:3.0:120:1.0`). x dao động `sin(t*speed)*amp` quanh vị trí gốc, chân bước theo pha `sin(t*speed*2)*0.5`. Áp dụng cho nhân vật chính (MC) ở các cảnh kể chuyện, nhân vật phụ đứng yên.
- **Chớp mắt**: mỗi ~2.8s nhắm 3 frame
- **Lip-sync**: faster-whisper word timings → miệng mở/đóng `sin(t*18)` khi có từ đang đọc. Giọng đọc TTS → chính xác ~98%
- **Speech bubble**: bong bóng trắng viền đen + đuôi tam giác, tự wrap text

## Layout — vị trí bubble/nhân vật/caption (đã fix sau khi user xem demo)

- **Speech bubble CỐ ĐỊNH phía trên** `draw_bubble(ctx, W//2, 70)` — KHÔNG đặt trên đầu nhân vật (bubble dài che kín nhân vật, vision check thấy "chỉ lộ đỉnh đầu"). Bubble luôn ở đỉnh màn hình, nhân vật ở dưới.
- **Nhân vật: `y = H - 150`, scale mặc định 3.45** — đứng TRÊN caption bar đáy (H-90→H). Các mức đã test: `y=H-25/H-40` → chân bị caption cắt; `y=H-100` + scale 1.15 → đủ nhưng nhân vật nhỏ quá user chê ("Cho người MC to gấp 3"); **scale 3.0-3.45 + y=H-150** = nhân vật lớn, đầy đủ đầu/thân/tay. Chân tối màu khó thấy trên nền tối là bình thường.
- **Thứ tự vẽ**: background → characters → bubble (đỉnh) → caption bar đáy (H-90→H). Caption vẽ SAU cùng nên nhân vật phải đứng trên y=H-90.

## Logo hổ (user duyệt 2026-08-01: FLUX + chroma cutout)

**Quy trình chuẩn (đã duyệt):**
1. `image_generate` FLUX: "Flat vector logo of a fierce tiger head facing directly forward, symmetrical, golden orange with black stripes, bold black outlines, isolated on plain solid white background, no text" (square)
2. `cutout.py cut()` method=**chroma** (nền trắng đơn giản → nhanh, không cần rembg): `cut(src, dst, method="chroma", trim=True)` — tolerance mặc định 34 đủ cho nền trắng
3. Làm sạch: `a[a[:,:,3] < 40] = 0` + `thumbnail((512,512))` → `tiger_logo.png`
4. Pipeline cartoon tự detect `/root/cartoon/tiger_logo.png` (danh sách `_LOGO_CANDIDATES`) → overlay góc phải 110px

**Pitfall:**
- rembg cắt hổ cam nền nâu → chỉ giữ 1% (nền trùng màu lông) — phải dùng ảnh nền tương phản
- Nền trắng phẳng → chroma chuẩn hơn rembg (nhanh + sạch)
- `cut()` KHÔNG nhận kwarg `tolerance` (hardcode 34 trong `_cut_chroma`)
- FLUX hổ chính diện nền trắng = 1024px, cắt xong 717px → resize 512px vẫn nét

**Các logo đã thử (theo thứ tự):** bạch hổ ảnh thật (rembg) → hổ cam ảnh thật (rembg, cắt hỏng nền nâu) → khiên+hổ Cairo tự vẽ (mũi trái tim sửa thành thang) → **hổ FLUX chính diện + chroma = CHUẨN** ✅

## Giọng hài hước (user đã duyệt 2026-07-31 — "Hài quá" ✅)

```bash
edge-tts --voice vi-VN-NamMinhNeural --rate=+30% --pitch=+25Hz --file script.txt --write-media voice.wav
```
- **Setting chuẩn hiện tại:** `VOICE_RATE="+30%"`, `VOICE_PITCH="+25Hz"` trong `build_voice()`
- Mẹo script hài: thêm tiếng đệm "Ơ!... À,... Hả?... Ối giời ơi,..." đầu câu
- Giọng nghiêm túc (tin tức): `--rate=-5%`, không pitch
- Giọng nữ hài: `vi-VN-HoaiMyNeural` cùng rate/pitch

## Pipeline code

1. `parse_script()` — đọc SCENE blocks
2. `build_voice()` — edge-tts `vi-VN-NamMinhNeural` với `VOICE_RATE="+30%"` `VOICE_PITCH="+25Hz"` (giọng hài — xem section trên) đọc toàn bộ caption
3. `get_word_timings()` — faster-whisper `medium`, `word_timestamps=True, vad_filter=False` → words.json
4. `render_video()` — tính duration mỗi scene theo tỷ lệ word count → render PNG từng frame (cairo) → ffmpeg mux voice

## ⚠️ Pitfalls cairocffi (đã dính — đừng lặp lại)

- **KHÔNG có `ctx.rounded_rectangle()`** — viết helper `rounded_rect(ctx,x,y,w,h,r)` bằng arc (xem code). Dùng `sed` thay toàn bộ `ctx.rounded_rectangle(` → `rounded_rect(ctx, `
- **KHÔNG có `ctx.LINE_CAP_ROUND`** — dùng số `1` (`ctx.set_line_cap(1)`)
- **`ctx.set_source_rgb()` chỉ nhận 3 args** — alpha phải dùng `set_source_rgba(r,g,b,a)`
- **`ctx.select_font_face("DejaVu Sans", 0, 1)`** — dùng số (0=normal, 1=bold), KHÔNG dùng `ctx.FONT_SLANT_NORMAL`/`ctx.FONT_WEIGHT_BOLD`
- **`cairo` phải import ở module level** (không chỉ trong hàm) — `import cairo` (cairocffi cũng được)
- Key mismatch dễ mắc: `parse_script` tạo `scene["chars"]`, `render_frame` đọc `scene["chars"]` — giữ đồng nhất

## Render

- 1280x720 @ 25fps, `-preset medium -crf 20`. 13s = 322 frames ~ 1-2 phút render trên VPS 1 core
- Frame PNG ~100KB/frame — xoá `out/frames/` sau khi xong
- Mux: ffmpeg frames + voice.wav `-shortest`

## Logo thương hiệu (đầu hổ) — overlay góc phải (2026-07-31)

Pipeline tự động overlay logo góc trên-phải nếu tìm thấy file. Tạo logo từ ảnh Pexels bằng hàm `cut()` của vox-story:

```python
# 1. Tải ảnh chủ đề từ Pexels (chọn nền mờ/đơn giản để rembg cắt sạch)
# 2. Cắt nền bằng cutout.py — 2 method:
#    - method="rembg"  : ảnh thật Pexels (nền phức tạp/bokeh)
#    - method="chroma" : ảnh nền TRẮNG thuần (ảnh FLUX gen / AI) — nhanh, sạch hơn rembg
import sys; sys.path.insert(0, "/root/vox-story")
from pathlib import Path
from pipeline.cutout import cut
cut(Path("tiger2.jpg"), Path("logo_tiger2.png"), method="rembg", trim=True)
#    LƯU Ý: cut() KHÔNG nhận kwarg tolerance= — chroma dùng mặc định 34, đừng truyền thêm

# 3. Làm sạch: trim bbox + xóa pixel alpha < 40 (bỏ sót nền/rác) + thumbnail ~200px
from PIL import Image
import numpy as np
img = Image.open("logo_tiger2.png").convert("RGBA").crop(Image.open("logo_tiger2.png").getbbox())
a = np.array(img); a[a[:,:,3] < 40] = 0
img = Image.fromarray(a).thumbnail((200, 200))
img.save("tiger_logo.png")
```

Pipeline tự detect theo thứ tự: `/root/cartoon/tiger_logo.png` → `logo_tiger2.png` → `logo_tiger_face.png` (biến `LOGO_TIGER`/`LOGO_TIGER_PATH` ở đầu file, `None` = tắt). Render: `cairo.ImageSurface.create_from_png` load 1 lần ở module level (không load mỗi frame), vẽ 110px góc trên-phải sau caption. Lưu ý dùng `logo.get_width()/get_height()` (ImageSurface không có `.width/.height` attribute).

### Logo FLUX vẽ đầu hổ chính diện → cắt chroma (BẢN CUỐI user duyệt 2026-07-31)

User chốt: **"Cho flux vẽ đầu hổ chính diện rồi lấy về cắt xung quanh viền"** — bỏ ảnh thật Pexels và bỏ logo khiên Cairo. Quy trình:

```python
# 1. image_generate: prompt "Flat vector logo fierce tiger head facing directly forward,
#    symmetrical, golden orange, black stripes, isolated on plain solid WHITE background,
#    no text" (aspect square) — user ĐÃ cho phép FLUX cho logo (không phải scene/ảnh nền video)
# 2. Tải ảnh về, cắt nền bằng method="chroma" (nền trắng đơn giản → nhanh, không cần rembg):
from pipeline.cutout import cut
cut(Path("flux_tiger.png"), Path("flux_tiger_cut.png"), method="chroma", trim=True)
#    LƯU Ý: cut() KHÔNG nhận kwarg tolerance (mặc định 34) — đừng truyền tolerance=
# 3. Làm sạch + resize như trên (alpha < 40, thumbnail 512) → tiger_logo.png
```

Kết quả: FLUX vẽ đầu hổ chính diện đối xứng kiểu vector/emblem, nền trắng thuần → chroma cắt 48% opaque, sạch không viền. Khiên Cairo (`make_shield_logo.py`) và ảnh Pexels rembg là các bản thử trước — giữ làm fallback, không phải default.

**Quy tắc chọn method cắt nền:** nền TRẮNG/TƯƠNG PHẢN cao → `chroma` (nhanh, sạch). Nền phức tạp/bokeh → `rembg` (cần ảnh nền tương phản với chủ thể, nếu trùng màu chỉ giữ ~1% — xem pitfall dưới).

**Kinh nghiệm chọn ảnh nguồn (user đã duyệt 2026-07-31):** ✅ **Hổ cam CHÍNH DIỆN nhìn thẳng camera** là logo chuẩn (Pexels photo `9131012` "tiger looking straight at camera" → `tiger_front3.jpg`), cắt 70% opaque, sạch. Ảnh nền bokeh đơn giản cắt sạch hơn ảnh nền gạch/chuồng thú (sót dây thừng, viền lông răng cưa).
- **Pitfall rembg:** ảnh nền TRÙNG MÀU với lông hổ (nền nâu cam) → rembg cắt hỏng chỉ giữ **1% opaque** (cảnh báo "almost nothing was kept — wrong method"). Phải chọn ảnh nền **tương phản** với chủ thể (nền xanh đậm/tối vs lông cam, hoặc nền mờ) thì mới cắt sạch (70%+).
- Ảnh nghiêng/3/4 mặt (ngáp, cúi đầu) → user không ưng; ưu tiên chính diện đối xứng.

### Logo khiên + đầu hổ stylized (vẽ vector Cairo — bản thử, giữ làm fallback)

User gửi ảnh logo **huy hiệu: khiên navy viền vàng + đầu hổ stylized** (kiểu Detroit Tigers/emblem) → thử vẽ vector Cairo (`/root/cartoon/make_shield_logo.py`): khiên cong đáy nhọn, viền vàng 2 lớp, đầu hổ cam stylized (tai tam giác, sọc chữ V trán, mắt trắng + đồng tử, mũi hình thang — KHÔNG trái tim vì lông mày dữ, mõm kem, râu 3 sợi), dải băng vàng đáy khiên. Vector sạch hơn ảnh cắt, scale bao nhiêu cũng nét, không cần rembg. Export `logo_tiger_shield.png` → copy thành `tiger_logo.png` để pipeline tự detect. **KHÔNG phải bản cuối** — user chốt FLUX (xem section trên).

## ⚠️ Pitfall cairo `new_path()` (đã dính — mắt vẽ bị đen kịt)

`ctx.arc()` **append vào current path** — nếu không xóa path giữa các hình, hình sau fill/stroke chồng lên hình trước (mắt phải vẽ thành đốm đen kịt trong khi mắt trái bình thường — vision check báo "eyepatch"). **Bắt buộc `ctx.new_path()` trước mỗi `arc()`/`move_to()` độc lập**, đặc biệt khi vẽ nhiều hình lặp (2 mắt, 2 tai, nhiều sọc). `fill()`/`stroke()` tự clear path, nhưng đừng dựa vào đó khi có `fill_preserve()`/`stroke()` xen kẽ.

## Dùng cho video tài chính kiểu ABTC (đã làm 2026-08-01 — user duyệt)

Pipeline cartoon là lựa chọn thay thế cho `anh-ba-tai-chinh-style` (MC nữ vector Cairo) khi user muốn **nhân vật hoạt hình + giọng hài**. Đã sản xuất video "6 Lời Khuyên Khi Nhận Lương" (1:49, 18 cảnh, 985 từ) — cấu trúc script chuẩn: **Hook so sánh 2 người → 6 lời khuyên → Kết + CTA "bình luận số một"**. Template đầy đủ: `templates/abtc-6-loi-khuyen.txt`.

- Mỗi lời khuyên = 2-3 cảnh: giới thiệu (MC) → ví dụ chart (`bg=chart`) → tranh luận hài (nhân vật phụ hỏi ngớ ngẩn, MC sửa sai)
- `speech` viết số ngắn gọn ("35 triệu"), **caption viết số bằng chữ** ("ba mươi lăm triệu") vì caption là text TTS đọc — số bằng chữ giúp edge-tts đọc chuẩn
- **Tỷ lệ thời lượng thực tế (giọng hài +30%):** 985 từ ≈ 1:49 (109s); 707 từ ≈ 1:30. Ước lượng: **~9 từ/giây** với rate +30% (KHÔNG phải 5 phút cho 985 từ như ước đoán đầu tiên). Render VPS 1 core: ~15-20 phút cho ~2700-3000 frames (1:50 video) — dùng `background=true` + notify
- Nhân vật `nam` = MC chính; `nu`/`gia`/`tre` = người hỏi để tạo hài; `nam` dùng `walk` ở cảnh kể chuyện

## Mở rộng

- Thêm nhân vật: thêm dict vào `CHARACTERS` (màu áo/hair/skin + `hair_style` short/bun/bald/spiky + accessory glasses/beard/tie)
- Thêm bối cảnh: thêm nhánh trong `draw_background(ctx, bg_type, t)`
- Muốn kiểu hoạt hình nặng hơn (lip-sync phức tạp, đa cảnh liền mạch): repo `Automate-Animation/synctoon` (cần Google API key + Docker) hoặc `lukerbs/pytoon` (EN only) — đã khảo sát, synctoon gần kiểu KIẾN THỨC THÚ VỊ nhất nhưng kém tự do hơn pipeline này

## Chi phí: $0
