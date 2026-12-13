---
name: phim-dien-anh
description: Làm phim hoạt hình làng quê/cổ tích bằng Veo 3 theo kỹ thuật Hiên Nhà 199x — cấu trúc cold open quay ngược, luật thoại bình dân viết lời không giống AI, prompt góc quay điện ảnh (viễn/toàn/trung/cận mặt/insert vật, nét mặt cơ mặt, lướt camera, đổi hướng bằng cắt reverse angle), pipeline clip 8 giây và QC từng clip.
---

# Phim điện ảnh làng quê bằng Veo 3 — kỹ thuật Hiên Nhà 199x

Skill này ghi lại kỹ thuật làm phim hoạt hình làng quê/cổ tích bằng **Veo 3**:
kịch bản thoại bình dân + prompt góc quay điện ảnh + dựng cắt shot ngắn.
Dùng lại được cho truyện làng quê, cổ tích, chuyện gia đình xưa.

Quan hệ với skill **giay-cat-paper-cut-video**: hai skill dùng chung luật thoại
bình dân (mục đó đã ghi vào giay-cat-paper-cut-video ở commit `983d9601`).
Khác nhau ở phần diễn xuất: giấy cắt là ảnh lớp parallax + giọng TTS,
không có khẩu hình; **phim-dien-anh là bản Veo** — thoại tiếng Việt khớp
khẩu hình, giọng diễn theo vai, tiếng động tại chỗ sinh cùng hình.

## Nguồn nghiên cứu và số liệu thật

- Video phân tích: "Cây Khế Chắn Long Mạch & Cái Kết Nghẹn Lòng" — kênh
  Hiên Nhà 199x, https://youtu.be/UkPtqiWF4Io
- Dài **20 phút 26 giây**, 3840x2160, đăng **04/12/2026**, khoảng
  **405 nghìn lượt xem sau 9 ngày** (kiểm tra 2026-12-13).
- Phụ đề tự động: khoảng **2.850 từ**, **~140 từ/phút**, **78 lượt thoại**.
- Đo cắt cảnh tự động trên bản tải 360p: khoảng **321 shot**, trung vị
  **3,5 giây/shot** — clip Veo tối đa ~8 giây còn được cắt nhỏ khi dựng.
- Đo chuyển động khung hình tại 10 mốc: camera chủ yếu **đứng yên hoặc trôi
  rất chậm** (dịch 0-1px/giây ở bản 320px), chỉ vài đoạn lia ngang rõ.
  Cảm giác điện ảnh đến từ **đổi cỡ cảnh khi cắt**, không phải máy quay
  chạy liên tục.
- Công cụ sản xuất là Veo 3 (user cho biết, khớp với khẩu hình thoại tiếng
  Việt, tiếng ho/cười sinh cùng hình, biển hiệu chữ Việt đọc được).

Đây là **phân tích format** từ video công khai, không sao chép kịch bản,
nhân vật hay hình ảnh của kênh. Kỹ thuật dưới đây suy ra từ quan sát và đo
shot, không phải tài liệu nội bộ của kênh.

## 1. Cấu trúc format kể chuyện

1. **Cold open bằng câu thoại độc nhất (giây 3):** không giới thiệu nhân
   vật, không lời dẫn. Một câu nói phũ của nhân vật phản diện ném thẳng vào
   khán giả, gây tò mò "sao lại nói thế?".
2. **Quay ngược thời gian:** lời dẫn ngắn đặt mốc (xóm, năm) và nói rõ câu
   nói ấy bắt nguồn từ mấy ngày trước đó. Khán giả xem để chờ cảnh câu độc
   **lặp lại nguyên vẹn trong đủ ngữ cảnh** — điểm bùng nổ cảm xúc (trong
   video mẫu khoảng phút 7).
3. **Giới thiệu nhân vật bằng chi tiết đời sống, không bằng tính từ:**
   hoàn cảnh kể qua vật cụ thể — tiền tuất, quả trứng gà luộc, vạch đo
   chiều cao khắc trên thân cây. Mỗi nhân vật có một **vật neo** lặp lại
   suốt phim (cây khế, xưởng xát gạo, võng đay; với Tấm Cám: giỏ tép,
   cá bống, giày thêu, quả thị).
4. **Cảnh thoại là xương sống, lời dẫn chỉ làm cầu nối:** lời dẫn xuất hiện
   ở đầu cảnh để nhảy thời gian/địa điểm, phần còn lại nhân vật tự nói.
5. **Khoảng lặng hình ảnh giữa các nhịp:** đoạn 10-25 giây không thoại —
   cảnh làng, tay bốc gạo, chân đi dép tổ ong, rổ khế — nhạc và tiếng động
   làng quê lấp đầy. Phim ngắn rút còn 5-10 giây. Nhịp thở chậm, hoài niệm.
6. **Kết ấm bằng sinh hoạt nhỏ, không giảng đạo:** hối hận thể hiện bằng
   hành động (mắc võng, hái khế, mời nước chè), bài học nhân quả để kết
   quả tự nói. Lời kêu gọi đăng ký kênh để cuối, giọng nhẹ.

Hình ảnh mẫu: hoạt hình 2D phong cách anime mềm, làng quê miền Bắc thập
niên 90 (nhà mái ngói, sân gạch, hàng rào tre) hoặc làng cổ tích tùy truyện;
logo kênh góc trên, nút đăng ký nhỏ góc dưới phải; không phụ đề cháy trên
hình; cảnh kết tranh minh họa tĩnh ấm áp kèm linh vật kênh.

## 2. Luật thoại bình dân — viết lời không giống AI

Đếm trên phụ đề video mẫu: bác 42 lần, cháu 29, bà 26, anh 21, con 21,
chú 16; tiểu từ ơi 12, đấy 15, ạ 10, nhé/nhá, hả, thôi rải khắp.

1. **Xưng hô theo quan hệ làng trong mọi câu.** Người nói gần như luôn gọi
   người nghe bằng vai vế (bác, cháu, bà, anh, chú) thay vì tên riêng hay
   đại từ trung tính. Dấu hiệu mạnh nhất: AI viết "ông ấy nói với anh ta",
   người làng nói "bác nói cháu nghe này".
2. **Cảm xúc đi qua vật cụ thể, không qua tính từ trừu tượng.** Thương cháu
   = cho quả trứng gà bảo mẹ luộc; nhớ người đã khuất = vạch đo chiều cao
   trên thân cây; tham = nhắc tiền tuất nằm mốc trong rương. Cấm kiểu
   "bà rất yêu thương cháu", "anh ta tham lam ích kỷ".
3. **Tiểu từ cuối câu và câu cụt.** ơi, ạ, đấy, nhé, nhá, hả, à, thôi; câu
   ngắt giữa chừng, lặp lại, tự sửa. Thoại viết cho hơi thở thật: cụm
   5-10 từ, nghỉ, cụm tiếp — cũng là cụm Veo/TTS đọc tự nhiên nhất.
4. **Khẩu ngữ và thành ngữ Bắc bộ dùng thưa.** Mỗi cảnh tối đa một câu cửa
   miệng dân gian (kiểu ăn cháo đá bát, phí của trời, cạch mặt). Dày quá
   thành sáo, thưa mới thật.
5. **Người xấu nói thẳng lợi ích, người tốt nói việc nhỏ.** Nhân vật phản
   diện tính toán tiền bạc thành tiếng, không tự nhận mình xấu; nhân vật
   tốt ít nói triết lý, chỉ nhường nhịn và làm. Bài học không ai đọc lên.
6. **Con số và mốc cụ thể.** Năm, số tiền, số ngày, cân gạo, chỉ vàng —
   chi tiết đo đếm được làm câu chuyện có thật. Tránh "nhiều năm trước",
   "một số tiền lớn".
7. **Lời dẫn ngắn và có giọng kể chuyện làng.** Người kể chỉ nối cảnh,
   thỉnh thoảng buông một câu nhận xét mộc, không tóm tắt cảm xúc thay
   khán giả.

### Bảng xưng hô theo quan hệ

| Quan hệ | Gọi nhau |
|---|---|
| Ông/bà – cháu | ông/bà ↔ cháu, con |
| Bác/chú/cô/dì – cháu | bác/chú/cô/dì ↔ cháu |
| Anh/chị – em | anh/chị ↔ em |
| Cha/mẹ – con | bố/mẹ, thầy/u (xưa) ↔ con |
| Mẹ kế – con chồng | mẹ ↔ con (lạnh thì gọi tên trống) |
| Vợ chồng quê xưa | mình, nhà tôi, ông/bà + tên con |
| Vua – dân | ta/trẫm ↔ ngươi, dân thường tự xưng con/dạ |
| Bụt – người | con ↔ ông, dạ thưa ông |
| Hàng xóm | bác/chú/thím + tên, cháu/con |

Tiểu từ dùng được: ơi, ạ, nhé, nhá, đấy, thôi, hả, à, chứ, mà, rồi, nào,
kia, ấy, này. Tối đa 1-2 tiểu từ/câu, rải đều chứ không dồn.

### Ví dụ đối chiếu (Tấm Cám)

- Cám (đanh, tính toán): "Chị Tấm ơi, đầu chị lấm hết rồi kìa. Hụp xuống
  gội cho sạch đi, về nhà mẹ lại mắng cho bây giờ."
- Tấm (khóc, câu cụt): "Giỏ của chị đâu rồi? Em lấy hết tép của chị à...
  Chị mò từ sáng tới giờ, mới được có ngần ấy thôi mà."
- Ông Bụt (mộc, việc cụ thể): "Nín đi con. Trong giỏ còn con cá bống đấy.
  Đem về thả xuống giếng, trưa nào cũng mang cơm ra cho nó ăn. Đừng nói
  với ai, nghe chưa?"
- Vua (ngắn, thật): "Giày của ai đây? ... Chân ai đi vừa chiếc giày này,
  ta rước về làm vợ."
- Mẹ kế (sững sờ, khẩu ngữ): "Ơ hay... Con Tấm đấy à? Sao nó lại ở đây?"

Câu văn viết phải tránh: "Mời nàng về cung cùng ta", "vô tình đánh rơi",
"ngỡ ngàng nhìn theo".

### Checklist tự kiểm trước khi sinh clip/thu giọng

- [ ] Mỗi câu thoại có xưng hô vai vế chưa?
- [ ] Cảm xúc đã đi qua vật/việc cụ thể chưa, còn tính từ trừu tượng nào?
- [ ] Có tiểu từ cuối câu chưa, có dày quá 2/câu không?
- [ ] Câu có chia cụm hơi thở 5-10 từ chưa?
- [ ] Thành ngữ tối đa 1 câu/cảnh chưa?
- [ ] Người xấu có nói thẳng lợi ích, người tốt có tránh giảng đạo chưa?
- [ ] Có con số/mốc cụ thể thay cho nói chung chung chưa?
- [ ] Lời dẫn có ngắn và chỉ nối cảnh chưa?
- [ ] Câu thoại có vừa 8 giây clip Veo không (khoảng 20-25 từ/câu dài nhất)?

## 3. Kỹ thuật prompt Veo 3

### Công thức 1 prompt = 7 lớp, theo thứ tự

1. **Cỡ cảnh + góc máy** (đặt đầu câu, Veo nghe theo nhất)
2. **Chuyển động camera** (một động tác duy nhất/clip)
3. **Nhân vật khóa** (tả cố định lặp nguyên văn mọi clip: tuổi, mặt, tóc,
   áo, dáng)
4. **Hành động** (một hành động chính, động từ cụ thể)
5. **Nét mặt + ánh mắt** (cơ mặt cụ thể, hướng nhìn)
6. **Thoại** trong ngoặc kép, kèm giọng và cảm xúc nói
7. **Âm thanh + phong cách + cấm** (tiếng làng, nhạc nhẹ,
   `no subtitles, no text, no watermark`)

### Bảng cỡ cảnh

**Viễn cảnh mở cảnh (establishing wide shot)** — đầu mỗi cảnh mới, 3-5
giây, không thoại hoặc lời dẫn:
`Extreme wide establishing shot, slow dolly-in, a quiet 1990s northern Vietnamese village at dawn, tiled-roof houses, bamboo fence, starfruit tree in a brick courtyard, soft golden light, gentle mist, 2D anime film style, peaceful village ambience, birds chirping, no people close to camera, no text, no subtitles.`

**Toàn cảnh sân nhà (wide shot)** — nhân vật nhỏ trong khung, thấy quan hệ
người - nhà - cây:
`Wide shot at eye level, static camera, [khóa nhân vật] stands in the brick courtyard looking up at the old starfruit tree, hands behind his back, morning light through leaves...`

**Trung cảnh hai người (medium two-shot)** — cảnh thoại chính, thấy từ thắt
lưng lên, quay qua vai một người:
`Medium two-shot, over-the-shoulder from behind the nephew, the old aunt faces camera...`
Đổi hướng bằng cắt sang góc ngược (reverse angle), giữ trục 180 độ:
người A luôn nhìn sang trái, người B nhìn sang phải.

**Cận cảnh mặt (close-up)** — chỉ ở câu thoại đắt nhất của cảnh, tả cơ mặt
từng chi tiết:
`Close-up on her face, slow push-in, eyes glistening with held-back tears, lips trembling slightly, she blinks slowly and looks down, wrinkles deepening as she forces a small sad smile, she says in a frail northern Vietnamese voice: "..."`

Từ khóa nét mặt hiệu quả (Veo diễn được cơ mặt, không diễn được tính từ):
`eyebrows raised/furrowed, eyes narrowing, jaw clenched, lips pressed thin, chin trembling, forced smile, eyes darting away, stare fixed, blink slowly, tears welling but not falling`.

**Cận cảnh vật/tay/chân (insert shot)** — kể chuyện không thoại, chèn giữa
hai câu thoại để giãn nhịp: tay bốc gạo, dép tổ ong bước qua cổng, rổ khế,
giỏ tép trống, chiếc giày thêu:
`Extreme close-up insert shot, static camera, an old wrinkled hand scoops rice from a burlap sack, grains falling slowly between fingers, warm afternoon light, soft rustling sound, no faces, no text.`

### Chuyển động camera: ít nhưng đúng chỗ

- **Đứng yên (static / locked-off):** mặc định cho cảnh thoại.
  `static camera, locked-off shot`.
- **Đẩy chậm vào mặt (slow push-in / slow dolly-in):** chỉ ở câu thoại cảm
  xúc nhất, đi từ trung cảnh tới cận cảnh trong 8 giây.
- **Lướt ngang (slow pan left/right):** mở cảnh làng, hoặc lia từ vật neo
  sang nhân vật. Ghi rõ hướng và điểm dừng:
  `slow pan right from the starfruit tree to reveal the old woman sitting on the porch`.
- **Bám theo (tracking shot):** nhân vật đi qua sân/cổng, camera đi song
  song giữ khoảng cách.
- **Nghiêng xuống vật (tilt down):** từ mặt xuống tay cầm vật, hoặc từ ngọn
  cây xuống gốc.
- **Đổi hướng camera:** không quay vòng trong một clip; cắt sang clip mới
  với `reverse angle` / `over-the-shoulder from the opposite side`, giữ
  hướng nhìn đối nghịch nhất quán. Đổi hướng bằng dựng phim, không bằng máy
  quay xoay.
- **Cấm:** `orbit, drone flyover, whip pan, handheld shake` — phá chất làng
  quê yên tĩnh và làm mặt nhân vật trôi.

### Nhịp cắt mẫu cho 1 cảnh thoại 30-45 giây (5-6 clip Veo)

1. Viễn cảnh làng/sân 4s (lời dẫn hoặc tiếng chim)
2. Trung cảnh hai người, câu mở 8s
3. Cận cảnh mặt người nghe phản ứng, không thoại 3-4s (clip riêng)
4. Góc ngược trung cảnh, câu đáp 8s
5. Insert vật neo 3s (giỏ, giày, cây)
6. Cận cảnh mặt + push-in chậm, câu đắt nhất 8s

Bốn prompt hoàn chỉnh cảnh Tấm Cám ao làng nằm ở
`examples/prompt-tam-cam-ao-lang.md`.

## 4. Pipeline sản xuất

1. **Kịch bản theo nhịp clip 8 giây:** chia truyện thành beat, mỗi beat =
   1 clip = 1 hành động chính + tối đa 1-2 câu thoại (câu dài nhất khoảng
   20-25 từ). Áp cấu trúc mục 1 và luật thoại mục 2 ngay từ bản thảo.
   Ưu tiên **1 người nói/clip**, người kia phản ứng không thoại.
2. **Khóa nhân vật:** viết đoạn tả cố định cho từng nhân vật (tuổi, khuôn
   mặt, tóc, trang phục, dáng, vật neo) và **lặp nguyên văn** trong mọi
   prompt có nhân vật đó. Nếu dùng image-to-video, sinh ảnh chuẩn nhân vật
   trước và dùng làm khung đầu/tham chiếu.
3. **Kiểm tra quota + test 1 clip trước:** đường Veo sẵn có của user là
   gemini-veo qua gemini-web-api/Hermes trên VPS, đã ra clip 10 giây thật
   ngày 2026-12-12; quota từng cạn khi chạy loạt phim dài. Luôn test 1 clip
   thoại cận cảnh trước khi chạy cả loạt.
4. **Sinh clip theo beat:** prompt đủ 7 lớp; ghi lại prompt + file clip
   theo số beat để sinh lại đúng clip lỗi mà không đụng clip đạt.
5. **QC từng clip:** mặt có trôi/đổi người không, khẩu hình khớp thoại
   không, thoại đúng chữ và đúng giọng vai không, tay/ngón có dị dạng
   không, có chữ/phụ đề tự sinh trong hình không. Clip lỗi sinh lại riêng.
6. **Dựng:** cắt shot 3-5 giây từ clip 8 giây (bỏ đầu/cuối thừa), xen
   insert vật và khoảng lặng hình ảnh, nhạc nhẹ + tiếng làng dưới thoại,
   logo góc xuyên suốt, không phụ đề cháy (trừ khi cố ý làm bản phụ đề).
7. **Xuất bản:** kiểm tra frame từng cảnh + nghe toàn phim trước khi đăng;
   tiêu đề kiểu "vật neo + cái kết" và CTA nhẹ cuối phim.

**Quy mô thật để tính quota/thời gian:** phim 20 phút tương đương khoảng
150 clip Veo 8 giây nếu phủ kín thời lượng (sản xuất quy mô lớn, nhiều tài
khoản/quota hoặc gói trả phí); phim 90 giây khoảng 12-15 clip; một cảnh
thoại 30-45 giây khoảng 5-6 clip.

## 5. Pitfalls

- **Thoại dài quá 8 giây bị cắt cụt** hoặc Veo nói vội. Đếm từ trước:
  tối đa khoảng 20-25 từ cho một clip có thoại.
- **Hai người nói cùng một clip dễ loạn giọng**/đổi giọng giữa câu. Ưu tiên
  1 người nói/clip; người kia quay phản ứng không thoại ở clip riêng.
- **Mặt trôi khi camera chuyển động mạnh.** Cảnh thoại giữ static hoặc
  push-in rất chậm; cấm orbit/handheld.
- **Chữ trên biển hiệu dễ sai chính tả.** Nếu cần biển hiệu, ghi đúng chữ
  trong prompt và QC kỹ; không cần thì cấm chữ hẳn.
- **Phụ đề/chữ tự sinh trong hình:** luôn kèm `no subtitles, no text, no watermark` ở lớp 7 của prompt.
- **Nhân vật đổi áo/tóc/mặt giữa clip** nếu không khóa tả: lặp nguyên văn
  đoạn tả nhân vật, không viết lại theo trí nhớ.
- **Quota cạn giữa loạt:** kiểm tra quota trước, test 1 clip, sinh theo thứ
  tự ưu tiên cảnh đắt nhất trước nếu quota ít.

## 6. Giới hạn nói thẳng

- Kỹ thuật trong skill suy ra từ phân tích video công khai + đo shot/camera,
  không phải tài liệu nội bộ của kênh Hiên Nhà 199x; prompt thật của họ có
  thể khác chi tiết.
- Chưa test trọn pipeline Veo cho phim dài bằng skill này; mới kiểm chứng
  đường Veo ra clip 10 giây thật và phân tích format. Phim dài cần kiểm
  chứng quota, độ nhất quán nhân vật qua hàng chục clip và thời gian dựng.
- Luật thoại bình dân là phần kịch bản; chất "không giống AI" còn phụ
  thuộc giọng diễn/khẩu hình của Veo và khâu dựng.

## File trong skill

- `SKILL.md` — file này.
- `examples/prompt-tam-cam-ao-lang.md` — 4 prompt Veo hoàn chỉnh cảnh ao
  làng Tấm Cám (viễn cảnh, trung cảnh Cám nói, cận cảnh Tấm khóc, insert
  giỏ trống) theo công thức 7 lớp.
