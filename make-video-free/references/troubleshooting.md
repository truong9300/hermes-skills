# Lỗi thường gặp

## Alignment

**`Alignment failed: no overlap between script and transcript`**
`voice.wav` không phải bản đọc của script này. Kiểm tra xem có chạy `voice`
sau khi sửa `script.txt` không. Xoá `audio/` rồi chạy lại `voice` và `align`.

**`WARNING low coverage`** (dưới 60%)
Timing vẫn dùng được nhưng thô. Nguyên nhân thường gặp:
- Ngôn ngữ trong `align.language` không khớp giọng đọc
- Script có nhiều số, tên riêng lạ, hoặc ký hiệu mà ASR đọc thành chữ khác
- Model quá nhỏ — thử `large-v3`

Nếu coverage trên 75% thì kết quả gần như không phân biệt được với 95%, vì ta
chỉ dùng timeline chứ không dùng chữ.

**Cảnh dài bất thường sau khi align**
Kiểm tra `stats.longest_shot`. Trên 20 giây là một điểm chết — `review` sẽ báo.
Cách sửa: tách câu dài trong `script.txt` rồi chạy lại từ `segment`. Lưu ý việc
này reset manifest, nên prompt đã sửa tay sẽ mất.

**`No word timings in the manifest`** khi chạy `karaoke`
Manifest được tạo bởi bản cũ. Chạy lại `align` — word timings giờ được lưu.

## Gen ảnh

**Một số ảnh fail**
Chạy lại `images`, nó chỉ gen những ảnh còn thiếu. Nếu vẫn fail, đọc thông báo
lỗi in ra: `safety`, `rate limit`, `timeout` cần cách xử lý khác nhau.

**Bị safety filter chặn liên tục ở một cảnh**
Sửa prompt trong `manifest.json` rồi chạy `images --only <idx>`. Thường là do
từ ngữ bạo lực hoặc mô tả cơ thể trong prompt gốc.

**`FAL_KEY is not set`** dù đã export
Kiểm tra provider trong `config.json` — mỗi provider đọc biến môi trường khác
nhau: `FAL_KEY`, `REPLICATE_API_TOKEN`, hoặc token từ `gcloud`.

**Ảnh không đồng nhất tông màu**
`style_suffix` chưa đủ mạnh, hoặc bước `prompts` chạy trước khi có style bible.
Chạy `prompts --force` để dựng lại cả style bible lẫn toàn bộ prompt.

**Rate limit**
Giảm `images.concurrency` xuống 3.

## Render

**`ffmpeg failed`** ở bước clip
Thường là ảnh hỏng hoặc kích thước lạ. Kiểm tra file ảnh của cảnh đó mở được
không. Xoá clip đó rồi chạy lại `render`.

**Chuyển động Ken Burns bị giật từng nấc**
Ảnh gốc quá nhỏ. Pipeline upscale 2× trước `zoompan`, nhưng ảnh dưới 1024px vẫn
sẽ giật. Gen lại ảnh ở độ phân giải cao hơn.

**Phụ đề không hiện**
Kiểm tra `render.burn_subs`. Nếu `karaoke.enabled` bật mà chưa chạy `karaoke`
thì nó rơi về `subs.srt`; nếu cả hai đều thiếu thì không burn gì cả.

**Phụ đề hiện nhưng font sai / dòng tràn**
Font trong `karaoke.font` chưa cài trên máy. Chạy `fc-list : family` để xem
danh sách font thật có.

**Video ra dài hơn hoặc ngắn hơn audio**
`-shortest` cắt theo luồng ngắn nhất. Nếu lệch nhiều, kiểm tra tổng
`duration` các cảnh có bằng `stats.voice_seconds` không — nếu không, `align`
chưa chạy lại sau khi sửa script.

## Chart

**Bar race chậm**
Nó xoá và vẽ lại toàn bộ cột mỗi frame để đổi thứ hạng. Với hơn 12 tên hoặc
hơn 30 kỳ sẽ chậm rõ rệt. Gom bớt các mục nhỏ thành nhóm thay vì tăng `top_n`.

**`chart data not found`**
Đường dẫn trong spec là **tương đối với thư mục project**, không phải thư mục
chạy lệnh. Ví dụ đúng: `"data": "data/gold.csv"`.

**Đường biểu đồ vẽ xong quá sớm**
`hold_seconds` đang lớn so với `duration`. Số frame vẽ = `duration × fps −
hold × fps`. Giảm `hold_seconds` hoặc kéo dài cảnh.

## Cutout

**`almost nothing was kept`**
Sai method. Ảnh nền phức tạp mà dùng `chroma` sẽ ra như vậy — đổi sang `rembg`.

**`almost nothing was removed`**
Vật thể chiếm gần hết khung, hoặc `chroma` lấy nhầm màu góc. Thử `rembg`, hoặc
`grabcut` với bbox chỉ định.

**Viền vật thể có quầng màu nền cũ**
Tăng `erode` lên 2 trong spec. Đánh đổi là mất một chút chi tiết mép.

**Vật thể trông như dán vào**
Kiểm tra `motion` có khác chuyển động nền không, và `shadow` có bật không. Nếu
vẫn thấy giả, tăng `match_tone` lên 0.5.

## LED

**Không thấy viền**
`led.enabled` phải bật, và cảnh 1 mặc định không có viền (`first_shot: false`).
Kiểm tra ở cảnh thứ hai trở đi.

**Viền quá chói**
Giảm `intensity` xuống 0.7 và `glow` xuống 18.

**Đổi cấu hình mà viền không đổi**
Overlay được cache. Xoá `projects/<slug>/led.mov` và `.led.stamp` rồi render
lại — bình thường cache tự phát hiện thay đổi, nhưng nếu sửa trực tiếp
`pipeline/led.py` thì nó không biết.

## Chung

**Muốn làm lại từ đầu**
Xoá `manifest.json`, `out/`, `clips/` rồi chạy `all`. Giữ lại `images/` và
`audio/` nếu không muốn gen lại — pipeline sẽ nhận ra chúng đã có.

**Đang ở đâu rồi?**
`python run.py status --slug <slug>`
