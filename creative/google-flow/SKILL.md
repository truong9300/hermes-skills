---
name: google-flow
description: "Tạo ảnh/video trong Google Flow qua computer_use."
---

# Google Flow (labs.google/fx) — tạo ảnh/video bằng computer_use

Use khi user yêu cầu tạo ảnh/video qua link `labs.google/fx` (Flow, Flow Music...) và cần drive Chrome bằng computer_use — đặc biệt khi làm series ảnh cho video (anime, storyboard...).

## Quy trình

1. **Mở link**: `powershell -Command "Start-Process '<url>'"` (cmd //c hỏng trên git-bash). Chrome sẽ mở tab mới.
2. **Đăng nhập Google**: link Flow redirect về account chooser ("Đăng nhập bằng Google" / "Tiếp tục tới AI Test Kitchen"). Nếu danh sách có NHIỀU tài khoản → **hỏi user chọn** trước khi click (click vào account = element Hyperlink "Tên email").
3. **Studio**: sidebar trái (Tất cả nội dung / Hình ảnh / Nhân vật / Cảnh / Công cụ / Thùng rác), prompt box "Bạn muốn tạo gì?" ở đáy, model chip bên phải (vd `🍌 Nano Banana 2 crop_16_9 x2` — **x2 = sinh 2 ảnh/lần**, crop_16_9 = tỉ lệ).
4. **Tạo 1 ảnh**:
   - Click prompt box → `type` với **`delivery_mode="foreground"`** (Chrome chặn background text input với code `background_unavailable`; click thì background OK)
   - Tìm nút **`arrow_forward Tạo`** — CHỈ xuất hiện khi box có text; nút `add_2 Tạo` (`+`) là mở media picker, KHÔNG phải generate
   - Click generate → chờ **40-60s** (mỗi lần sinh ~2 ảnh)
5. **Verify bằng AX tree** (không cần vision): ảnh xong = Image element label "Hình ảnh được tạo" + alt text trong group label; đang chạy = text `%` (vd "99"). Canvas xếp grid 3 cột (~540x304/cell).
6. **Series nhiều cảnh**: lặp lại bước 4 — click box (element "Bạn muốn tạo gì?" reset sau mỗi lần sinh), type, tìm arrow_forward, click. Giữ prompt nhất quán: lặp lại mô tả nhân vật + style suffix (`anime style, Studio Ghibli inspired, vibrant colors, soft cinematic lighting, ..., widescreen 16:9`).

## Tải ảnh gốc về máy (2K)

Công thức mỗi ảnh: **right_click ảnh → click "Tải xuống" (foreground) → click "2K" (foreground) → đợi ~15-20s** → file vào `C:\Users\BAO\Downloads`, tên tự sinh theo prompt + timestamp (`Miko_and_dragon_facing_storm_202608061628.jpeg`...). Kiểm tra: `ls ~/Downloads` hoặc đọc Chrome History DB (copy file `User Data\Default\History` ra trước khi query SQLite — bị lock khi Chrome chạy).

**⚠️ BẮT BUỘC verify bằng tên file sau MỖI lần tải** (`ls -lat ~/Downloads | head -3`): tên file phản ánh đúng nội dung prompt vừa sinh. Nếu tên trùng prompt CŨ (vd `Girl_finds_sleeping_baby_dragon`) → đã tải nhầm cell ảnh cũ — **2 ảnh MỚI LUÔN nằm row1: (2804,564) và (3360,564)** (center (3074,716)/(3630,716)); đừng tin vị trí suy ra từ capture giữa chừng. Nếu tải nhầm, chỉ cần tải lại đúng row1 — file nhầm là bản trùng của ảnh cũ, vô hại (user tự xóa).

### Batch nhiều prompt (đã kiểm chứng: 7 prompt × 2 ảnh, ~12 phút)
Mỗi vòng: click prompt box (3513,1307) → `type` foreground → click arrow_forward Tạo (3788,1348) foreground → chờ **50s** → right_click (3073,715) [row1 col1] → capture đọc index Tải xuống → click foreground → capture đọc index 2K → click foreground → chờ **18s** → verify tên file → lặp cho (3629,715) [row1 col2] → sang prompt kế. Prompt box tự reset sau mỗi lần sinh.

- Tải xuống mở submenu: **1K (Kích thước gốc) / 2K (Đã tăng độ phân giải) / 4K** — **4K yêu cầu tài khoản trả phí**, luôn chọn **2K** (tự upscale on-demand ~15s).
- **2K thực tế = 2752×1536** (đủ cho 1080p/1440p). "x2" trong chip model nghĩa là sinh 2 biến thể/lần.
- Ảnh mới **prepend vào góc trên-trái canvas** (mới nhất ở đầu, đẩy ảnh cũ xuống) — đọc alt-text trên thẻ ("Hình ảnh được tạo image Baby dragon breathing golden flame") để map ảnh ↔ cảnh.

### Batch NHANH bằng extension h2dev_flow (đã kiểm chứng 2026-08: 7 prompt → 7 ảnh chỉ ~5 phút; thủ công 7 prompt × 2 ảnh ~40 phút)

Extension "h2dev_flow — Bulk Image cho Google Flow" (nằm `C:\Users\BAO\h2dev_flow\h2dev_flow`, load unpacked, đã cài) tự gõ prompt qua chrome.debugger → Enter → chờ ảnh mới → tự tải về. Cách chạy:

1. Mở project Flow → icon ⚡ → side panel phải hiện "Đã kết nối với Google Flow".
2. Dán prompt vào textarea — **mỗi dòng 1 prompt**. Prompt dài nên dùng clipboard: `clip < file.txt` (git-bash) rồi click textarea + `Ctrl+V` foreground — nhanh hơn type rất nhiều.
3. Đặt tên thư mục con (ô "Thư mục con") → bấm **Bắt đầu** (click foreground).
4. Theo dõi bằng `ls Downloads/<folder>/` (terminal rẻ hơn capture) — file vào `Downloads/<folder>/NNN_prompt-snippet.jfif`, ~1 file/phút. Queue panel hiện "N/7 xong".

**Điều kiện bắt buộc**: đóng DevTools (F12) trên tab Flow (chrome.debugger chiếm kênh); thanh vàng "h2dev_flow started debugging this browser" hiện → **để yên, không bấm Cancel**; side panel phải mở suốt quá trình; chỉ 1 tab Flow; **tab Flow phải là tab ACTIVE (foreground) suốt batch** — bấm Bắt đầu khi tab khác đang active → 0 ảnh về dù nút chuyển sang Dừng (queue đứng, `ls Downloads/<folder>` không tăng). Extension tự detach debugger khi xong.

**⚠️ User dùng máy cùng lúc = batch chết âm thầm** (dính 2026-08: user đang xem YouTube thiếu nhi, video dài 1h): tab Flow bị đẩy xuống nền giữa chừng → 0 ảnh dù bấm Bắt đầu lại khi tab đang active. TRIỆU CHỨNG: `ls Downloads/<folder>` = 0 sau 5+ phút, capture thấy Document = trang KHÁC (YouTube) chứ không phải "Google Flow". XỬ LÝ: không giật tab khỏi thứ user đang xem — báo user trạng thái + chờ họ rảnh (mọi thứ khác: prompts/TTS/nhạc đã sẵn sàng, chỉ cần tab Flow active ~8 phút). Chuyển tab bằng **Ctrl+Tab** (click vào tab item đôi khi KHÔNG ăn qua SendInput). Sau khi quay lại tab Flow: capture panel, nếu nút là **Bắt đầu** (không phải Dừng) → batch đã chết → bấm Bắt đầu lại.

**Pre-flight 3 kiểm tra trước khi Bắt đầu (đã dính cả 3, 2026-08)**:
1. Tab Flow phải là **project ĐÚNG**: phải thấy chip model `🍌 Nano Banana 2 crop_16_9 x1` (hoặc `Lite`) cạnh prompt box. Chrome restart có thể mở nhầm trang Flow khác (prompt box "Bạn muốn tạo gì?" + nút Tác nhân/Hướng dẫn/Cài đặt, KHÔNG có chip model) — extension vẫn báo "Đã kết nối", bấm Bắt đầu vẫn chuyển sang nút Dừng nhưng **0 ảnh về** (timeout, queue "0/1 xong"). FIX: `Ctrl+L` → gõ URL project (`https://labs.google/fx/vi/tools/flow/project/<id>`) → Enter → chờ load → kiểm tra lại chip model.
2. Flow **"Cài đặt tác nhân" → "Xác nhận trước khi tạo"** phải là radio **"Không bao giờ"**. Nếu đang "Luôn luôn" → extension gõ prompt nhưng Flow chờ xác nhận → timeout 4 phút, 0 ảnh. FIX: mở panel Cài đặt tác nhân (nút tune `Cài đặt` cạnh prompt box) → click radio "Không bao giờ" (tự động tạo nội dung) → nút **Lưu** → Bắt đầu lại.
3. **Ô "Thư mục con" phải đúng tên folder batch hiện tại** — sau Chrome restart ô này GIỮ GIÁ TRỊ CŨ (vd vẫn `ban-than` dù đang chạy batch `giay-cat`) → batch chạy bình thường nhưng ảnh về `Downloads/<folder CŨ>/`, lẫn tên với batch cũ. FIX: click ô folder → Ctrl+A → gõ lại tên đúng trước khi Bắt đầu. Nếu đã dính: phân biệt bằng mtime (`find -newermt`) hoặc prefix nội dung prompt.

**Chrome restart để chạy lại batch** (dính 2026-08): mở detached bằng `cmd //c start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "<url project>"` — chạy `chrome.exe` foreground trong terminal bị timeout kill cả Chrome. Bubble "Chrome didn't shut down correctly" → click **Restore**. Verify bằng `powershell Get-Process chrome` (tasklist grep -i chrome có thể bỏ sót). Chi tiết: `references/paper-cut-parallax.md`.

**⚠️ Ảnh có thể SAI NỘI DUNG dù tên file ĐÚNG** (dính 2026-08, panel P1 Tam Quốc): `waitForNewImage` bắt "ảnh mới xuất hiện trên canvas" — canvas đông ảnh cũ (40+ ảnh batch trước) làm nó tải nhầm ảnh khác; tên file sinh từ prompt nên TRÔNG đúng (`001_...-corrupt-Chinese-imperial.jfif`) nhưng nội dung sai (panel "triều đình Trung Hoa cổ" ra ảnh thời hiện đại). Với panel quan trọng (P1, cảnh chốt) → **gửi ảnh cho user xác nhận trước khi render**. Nếu sai: regenerate riêng prompt đó (batch 1 prompt, folder khác) → thay file trong `panels/` → xóa clip tương ứng trong `render/` (script skip clip đã có) → render lại.

**Đánh đổi chất lượng**: extension tải ảnh gốc **1K (1376×768, ~300-400KB)** — KHÔNG qua upscale 2K. Đủ cho video 720p/1080p nhẹ; nếu cần 2K cho panel quan trọng, tải lại ảnh đó thủ công (mục trên).

**Mỗi prompt tải ĐÚNG 1 ảnh** (ảnh mới đầu tiên xuất hiện trên canvas) — Flow vẫn sinh 2 biến thể nếu chip đang x2, nhưng extension chỉ lưu 1. Với video cần đúng 1 panel/prompt → chuyển chip sang **x1** cho nhanh gấp đôi (mục dưới).

### Chế độ x1 — batch lớn nhanh gấp đôi (kiểm chứng 2026-08)
Click chip model (vd `🍌 Nano Banana 2 crop_16_9 x2`) → panel settings mở (tabs Hình ảnh/Video, tỉ lệ 16:9..., model dropdown, **x1/x2/x3/x4**) → click tab **x1** → chip hiện `crop_16_9 x1`. 1 ảnh/lần ≈ **30s** (x2 ≈ 50s). Nên x1 khi mỗi prompt chỉ cần 1 panel (video review nhiều panel).

### Batch 40 panel chạy nền + TTS song song (kiểm chứng 2026-08)
- 40 prompt × x1 ≈ **35 phút tự chạy**; theo dõi bằng `ls Downloads/<folder> | wc -l` (terminal rẻ hơn capture).
- Trong lúc extension chạy (chiếm tab Flow + debugger), chạy edge-tts ở terminal **song song** — không xung đột (browser vs terminal).
- Khi đủ ảnh + voice → render pipeline đầy đủ (zoompan lẻ IN/chẵn OUT, voice adelay, nhạc nền, 2 pitfall `-shortest` + video-input-0) → **`references/multi-panel-render-pipeline.md`** (kèm bước chia sẻ uguu.se khi user yêu cầu "gửi lên uguu" — và catbox.moe khi cần link streaming).
- Cần VIẾT kịch bản story-manga kiểu "con dâu bị khinh thường → lật kèo" (theo kênh Googirl @googirl_manga mà user nghiên cứu): **`references/googirl-story-manga-playbook.md`** — công thức scat, title hook, chia phần, nhân vật nhất quán + bước ngoặt đổi trang phục.

**⚠️ HẾT CREDIT Nano Banana 2 (~130 ảnh/ngày, dính 2026-08)**: Flow free có hạn mức tạo ảnh/ngày (bonus ~50 + credit gốc). Triệu chứng: extension chạy nhưng `ls Downloads/<folder>` đứng nguyên (không file mới dù nút Dừng active); capture canvas thấy loạt card cảnh báo **"Không thành công — Bạn đã dùng hết hạn mức về số lượt tạo đối với 🍌 Nano Banana 2. Hãy thử dùng một mô hình khác."** (mỗi card có nút undo/Xoá). XỬ LÝ: Dừng batch (nút Dừng trong panel) → lấy số prompts còn lại (`sed -n '<start>,<end>p' prompts.txt`, nhớ thêm `printf '\n' >> prompts.txt` nếu dòng cuối thiếu newline) → **hỏi user fallback** (đợi reset credit / cắt kịch bản / dùng FLUX). User đã duyệt **FLUX** cho 9 ảnh còn lại: `image_generate` (aspect_ratio=landscape) từng prompt → `curl -sL -o panels/pXX.jpg <url>` → sửa build script dùng `panels/` trực tiếp (không cần IMG_SRC nếu panel tồn tại).

**→ ƯU TIÊN HƠN FLUX: chip 🍌 Nano Banana 2 Lite vẫn generate được khi bản thường hết credit** (user xác nhận 2026-08: chip tự đổi/hiện `Nano Banana 2 Lite crop_16_9 x1`, extension chạy bình thường ~30-40s/ảnh — 9 ảnh ~5 phút). Lite vẫn là Flow nên **style đồng bộ với batch cũ** (FLUX lệch style — đã phải thay lại). Không cần user duyệt (chỉ FLUX mới bị cấm tự ý). Sau khi đủ ảnh Lite: convert thay `panels/p32-40.jpg` → `rm -f render/clip3[2-9].mp4 render/clip40.mp4 render/video_silent.mp4 <final.mp4>` → build lại (script skip clip đã tồn tại).

**⚠️ File trùng tên khi chạy lô LẶP vào cùng folder**: Chrome tự đổi tên file trùng → `NNN_... (1).jfif`; batch mới đánh số lại từ 001 đè prefix file cũ (001-031) → KHÔNG phân biệt bằng tên. FIX: lọc theo mtime `find . -maxdepth 1 -name '*.jfif' -newermt '<YYYY-MM-DD HH:MM>' | sort` rồi map STT→panel (hoặc python `sorted(files, key=os.path.getmtime)`). Đừng dùng `ls | sed -n` — tên file có space/dấu phẩy làm vỡ lệnh; chuyển hẳn qua python/subprocess với quote đúng.

### Lồng tiếng đa nhân vật (dubbing kiểu Googirl — focus topic user 2026-08)

User muốn "giống lồng tiếng" / "giọng nhân vật thoại": mỗi nhân vật 1 giọng riêng, có hội thoại qua lại — không chỉ 1 narrator. Chi tiết: **`references/dubbing-multi-voice.md`**.

Tóm tắt:
- edge-tts VN chỉ có **2 giọng gốc** (vi-VN-NamMinhNeural nam, vi-VN-HoaiMyNeural nữ) → biến tấu **rate/pitch mỗi nhân vật** thành 5-7 giọng khác nhau (vd: nữ chính HoaiMy -6%/-5Hz; kẻ phản diện HoaiMy +12%/+15Hz the thé; nam phụ NamMinh +8Hz trẻ; nam chính NamMinh -15Hz trầm ấm).
- Kịch bản: mỗi panel `### P<N> — PROMPT:` + `--- P<N> — THOẠI:` với dòng `NHÂN_VẬT: lời thoại` → parse ra lines.json → gen 1 file mp3/dòng → render adelay mốc toàn cục + amix **chia nhóm ≤50 input** (giới hạn ffmpeg) rồi amix tổng + nhạc nền.
- **PITFALL edge-tts: `rate='0%'` và `pitch='0Hz'` bị `ValueError: Invalid rate/pitch`** (regex `^[+-]\d+Hz$`) — phải ghi dấu `+0%` / `+0Hz`. Dính 12/90 dòng fail âm thầm (retry 4 lần rồi THAT BAI). Luôn test 1 dòng trước khi chạy lô.

**Side panel trong AX tree**: nội dung panel nằm CUỐI AX tree (sau ~130 element canvas) — capture `max_elements=200+` mới thấy (textarea, ô folder, nút Bắt đầu/Dừng, "N/7 xong"). Vị trí ổn định khi panel mở: textarea (4125,689,332,134), folder (4125,911,276,40), Bắt đầu (4125,1102,260,42).

### Giấy cắt parallax 2.5D (paper-cut kiểu 季白羽 — "Học lỏm AI" TikTok)
Video phong cách giấy cắt cổ trang: **4 lớp PNG trong suốt** (nền chậm nhất → nhân vật chính/phụ → tiền cảnh nhanh nhất) zoom/pan khác tốc độ → chiều sâu 2.5D. Prompt nhân vật/tiền cảnh NHẤT ĐỊNH trên nền trắng trơn để PIL threshold tách nền (không cần rembg). Chi tiết pipeline + kịch bản 5 cảnh mẫu + cách tải video TikTok tham khảo (TikWM API — yt-dlp chết trên TikTok): **`references/paper-cut-parallax.md`**.

### Storyboard Studio (tool cộng đồng — ĐIỀU KHIỂN TỪ XA KHÓ, đã thử 2026-08)
- URL trực tiếp: `labs.google/fx/tools/flow/shared/tool/79c9d2e6-4ad6-4636-ad05-22022f8a5a74` (tìm qua web search — không mò gallery). Là tool **người dùng khác** (trang cảnh báo "Ứng dụng này là của một người dùng khác") → nút "Dùng thử trong một dự án" → chọn project.
- Trong project: **Tools → tab Templates = tool do Google tạo** (Simple Sketch, Scene Explorer, Mockup, Image Editor...); tool cộng đồng ở tab **Cộng đồng** (AI Subtitle Generator, Brand Carousel...). Tab Templates đôi khi KHÔNG nhận click qua SendInput — thử cả coordinate lẫn element index.
- Giao diện: tabs 1. Script / 2. Assets / 3. Storyboard; ô chat "Describe the story..." (dán kịch bản + Enter); nút Get Started; dropdown style (Realistic/3D Animation...).
- **⚠️ KHÔNG tự động hóa được đáng tin qua cua-driver**: dropdown style không expose option trong AX tree (click không mở menu); ô chat nhận dán text nhưng Enter không submit qua SendInput. **Quy tắc dừng sớm**: sau ~3-4 lần thử khác nhau mà UI không phản hồi → DỪNG, báo user trạng thái + đề xuất (dùng tay với URL này, hoặc dùng pipeline extension batch đã chạy ổn). User đã phản hồi rõ: "Phức tạp quá thì thôi" — không kéo dài vòng lặp đốt lượt.

## Dựng phim từ ảnh (Ken Burns + lời thoại)

`scripts/build_kenburns_film.py` — ảnh + lời thoại edge-tts (vi-VN-HoaiMyNeural, rate +8%) → MP4 1080p: zoompan từng ảnh → concat → adelay/amix lời thoại đúng cảnh → afade out. Đã chạy thành công 8 ảnh → phim 47.9s.

Pitfall mux: voice là input **1..N** (video = input 0) → filter phải dùng `[{k+1}:a]`; dùng `[{k}:a]` fail `Stream specifier ':a' ... matches no streams` (đã fix trong script).

### Nhạc nền YouTube miễn phí (đã kiểm chứng 2026-08)
- yt-dlp chạy không cần cài đặt: `uvx yt-dlp ...` (tự tải runtime).
- Chọn bài: `uvx yt-dlp "ytsearch8:no copyright music cinematic calm background" --print "%(id)s | %(title).60s | %(duration>%H:%M:%S)s | %(channel).30s" --skip-download` — đổi từ khóa theo mood video: horror/dark suspense (`no copyright dark suspense horror background`), epic sử thi (`no copyright epic chinese orchestral cinematic`), lofi... Kênh uy tín đã dùng OK: Infraction, NCS, Soundridemusic (horror cello), Pandora Journey / Dero7 (epic chinese), Background Music for Creators (chinese fusion).
- Tải: `uvx yt-dlp -f bestaudio -x --audio-format m4a -o music.m4a "https://www.youtube.com/watch?v=<ID>"` — kênh uy tín: **Infraction**, NCS (dùng miễn phí nhưng nên ghi credit trong mô tả video).
- Trộn nhạc nền + lời thoại (nhạc ~16% volume, fade in 2s, fade out 3s, giữ lời thoại rõ):
  `ffmpeg -i film.mp4 -i music.m4a -filter_complex "[1:a]atrim=0:<dur>,afade=t=in:st=0:d=2,afade=t=out:st=<dur-3>:d=3,volume=0.16[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out.mp4`

## Pitfalls

- **cua-driver chết giữa chừng** (`capture failed: this session has ended` / `list_apps` trả `[]`): THỬ capture lại 1 lần trước — driver đôi khi tự spawn session mới. Vẫn fail thì: `tasklist | grep -i cua` — thường 2 instance: 1 zombie nhỏ (~1.5MB) không kill được (elevated, access denied) nhưng VÔ HẠI, bỏ qua; 1 instance thật (~70-80MB). Kill instance thật theo PID: `MSYS_NO_PATHCONV=1 taskkill /F /PID <pid>`. Lưu ý `taskkill /IM cua-driver.exe /F` — gõ `//IM` trên git-bash BỊ LỖI `Invalid argument/option`, phải dùng MSYS_NO_PATHCONV hoặc theo PID. Capture kế tiếp tự spawn driver mới, không cần restart Hermes/Chrome.
- **Vision có thể không dùng được** (aux vision text-only → lỗi `unknown variant 'image_url'`) → làm việc hoàn toàn bằng `mode="ax"`, đừng chờ mô tả ảnh từ vision.
- **Element index chỉ hợp lệ tới capture kế tiếp** — index cũ bị refuse (`snapshot_id_required`) hoặc click nhầm element. Luôn capture_after để lấy index + snapshot mới. Nút arrow_forward nằm cuối AX tree (sau các Image elements); box prompt ~index 84-96.
- **Context menu khi click phải ảnh**: click phải TÂM ảnh (element Image/Hyperlink) → menu ĐẦY ĐỦ 10 mục (Yêu thích / Sử dụng lại câu lệnh / Tạo ảnh động / Thêm vào câu lệnh / Tải xuống / Đổi tên / Chia sẻ / Đặt ảnh bìa / Gắn cờ / Chuyển vào thùng rác). Menu NHỎ 2 mục ("Tạo bộ sưu tập / Tạo cảnh") chỉ xuất hiện khi click phải vào vùng ảnh bị che/đáy canvas — KHÔNG có Tải xuống. Đóng menu bằng **click vào vùng trống canvas**; Escape qua SendInput KHÔNG đóng được menu HTML của Flow.
- **Click vào menu item phải dùng `delivery_mode="foreground"`** (SendInput): background synthetic click KHÔNG ăn trên menu item của Flow (menu vẫn mở, không có gì xảy ra). Right_click mở menu thì background OK.
- **Toast "Quá trình nâng cấp chất lượng đã hoàn tất..." chồng nhau** — mỗi toast = 3 element (check_circle + Text + nút Đóng), nên index menu lệch **+3 mỗi lần tải** (chuỗi thực tế đã ghi: Tải xuống 43→48→54→57→60→63→66→69→72→75→78→81; **2K ≈ Tải xuống + 8**). Toasts nằm góc phải trên (x>4114) — không cản right_click row1 (x 2804-3900), không cần đóng; nhưng **luôn capture lại và đọc index mới sau mỗi bước, đừng đoán theo chuỗi**.
- **`coordinate=[x,y]` là capture-space, driver tự scale lên screen**: `screen = (origin_x + cx*scale, origin_y + cy*scale)`; cửa sổ này origin (2560,367), scale 1.32 = 1920/1456 (vd [561,442] → (3300,950)). Click element thì driver tự tính tọa độ — chỉ dùng coordinate khi không có element phù hợp.
- **Ảnh hàng đáy bị overlay che**: prompt bar (screen x 3230-3796, y ~1297-1334) và chip model (x 3619-3775, y 1333-1367) đè lên card ảnh cuối. Click phải trúng chip → menu GỐC Chrome (Back/Save as.../Inspect — vô dụng, phải Escape); trúng vùng hở → menu nhỏ 2 mục. **FIX: scroll canvas (foreground, wheel) cho ảnh lên giữa màn hình rồi right_click tâm ảnh.**
- User có thể đang thao tác cùng lúc trên máy (đóng tab, click phải). AX tree đổi bất thường → đừng click bừa, kiểm tra lại.
- Link project sau login có thể về trang chủ studio thay vì mở project — cứ tạo mới trên studio, không cần bám project cũ.
- Muốn gửi ảnh hiển thị cho user khi mình không xem được: chụp vùng cửa sổ bằng PowerShell `CopyFromScreen(x, y, 0, 0, size)` → lưu PNG → gửi `MEDIA:<path>`.
- Trang có disclaimer "Google Flow có thể mắc sai sót" — bình thường, không phải lỗi.
- **Ảnh .jfif (extension tải về) không hiện dạng photo trên Telegram** — gửi `MEDIA:` ra file đính kèm. Convert sang .jpg trước khi gửi: `python -c "from PIL import Image; im=Image.open(f); im.save(f.replace('.jfif','.jpg'),'JPEG',quality=92)"` (hoặc `cp` + đổi đuôi cũng đủ vì .jfif = JPEG).
