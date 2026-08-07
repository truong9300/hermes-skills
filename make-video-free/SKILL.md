---
name: make-video-free
description: Dựng video kể chuyện bằng ảnh tĩnh (faceless YouTube, narration + ảnh AI) hoàn toàn bằng Python + ffmpeg, không cần CapCut/Canva/Premiere. Gồm cắt script thành cảnh, sinh image prompt, voiceover, forced alignment để timing tự suy ra, gen ảnh song song qua API, biểu đồ chạy animation, tách nền ghép vật thể lên nền khác, phụ đề karaoke tô màu từng chữ theo giọng đọc, viền LED khi chuyển cảnh. LUÔN dùng skill này khi người dùng nhắc bất kỳ điều nào sau, kể cả khi không nói rõ tên công cụ - "làm video kể chuyện bằng ảnh", "video YouTube AI", "faceless video", "khớp ảnh với voice", "tạo SRT khớp giọng đọc", "phụ đề karaoke", "biểu đồ chạy animation", "bar chart race", "tách nền ghép lên nền khác", "cutout", "hiệu ứng LED chuyển cảnh", "Ken Burns", "gen ảnh hàng loạt", "dựng video tự động", "pipeline video", hoặc khi họ than gen ảnh và khớp phụ đề tốn thời gian, hoặc hỏi cách thay CapCut/Canva bằng code. KHÔNG dùng cho chiến lược kênh, chọn ngách, SEO, analytics - việc đó thuộc skill youtube-ai-faceless-channel.
---

# make-video-free

Bộ pipeline dựng video kể chuyện bằng ảnh, chạy hoàn toàn bằng Python + ffmpeg.

## Nguyên tắc cốt lõi

**Timing được suy ra, không được gõ.** Script và voiceover sinh ra một
`manifest.json` chứa `start`/`end` chính xác của từng cảnh. Ảnh, phụ đề,
biểu đồ, hiệu ứng LED đều đọc từ đúng file đó. Không có thao tác kéo timeline
nào, kể cả khi người dùng sửa script rồi chạy lại.

Đây là điểm khác biệt so với quy trình thủ công thông thường (viết script → gen
voice → dán prompt vào UI → tải ảnh → kéo vào CapCut → khớp tay). Khi tư vấn,
hãy chỉ ra rằng khâu "khớp tay" tồn tại chỉ vì bước sinh prompt không xuất
timing — sửa chỗ đó là bỏ được cả hai khâu tốn thời gian nhất.

## Bắt đầu

Copy `scripts/` ra thư mục làm việc rồi chạy. Không sửa file trong skill.

```bash
cp -r <skill>/scripts ~/vox-story && cd ~/vox-story
pip install -r requirements.txt
sudo apt install ffmpeg          # hoặc brew install ffmpeg
```

Biến môi trường (chỉ cần cái nào dùng đến):

```bash
export ANTHROPIC_API_KEY=...     # bước prompts
export ELEVENLABS_API_KEY=...    # bước voice
export FAL_KEY=...               # bước images (mặc định)
# thay thế: REPLICATE_API_TOKEN, hoặc `gcloud auth login` cho Vertex/Imagen
```

## Quy trình

```bash
mkdir -p projects/<slug>
# dán script tiếng Anh vào projects/<slug>/script.txt
# dòng chỉ có --- để ngắt chương

python run.py all --slug <slug>
```

Từng bước, cái nào lỗi chạy lại đúng cái đó — mọi bước đều resume được:

| Lệnh | Làm gì |
|---|---|
| `segment` | cắt script tại ranh giới câu thành cảnh ~10s |
| `prompts` | rút style bible từ toàn script, rồi viết image prompt theo lô |
| `voice` | render voiceover thành **một file duy nhất** |
| `align` | forced alignment → timing từng cảnh + word timings + `subs.srt` |
| `karaoke` | `subs.ass` tô màu từng chữ theo giọng đọc |
| `review` | chấm điểm cấu trúc, miễn phí, chạy trước khi tốn tiền gen ảnh |
| `images` | gen ảnh song song qua API |
| `render` | Ken Burns từng clip → nối → mix nhạc → burn phụ đề |
| `cutout` | tách vật thể khỏi ảnh thành PNG trong suốt |
| `status` | dự án đang ở đâu |

Chi tiết từng bước: đọc `references/pipeline-steps.md`.

## Ba loại cảnh

Mỗi segment trong manifest là một trong ba loại. Ảnh là mặc định; hai loại kia
bật bằng cách thêm khoá vào segment.

| Loại | Khoá | Dùng khi |
|---|---|---|
| ảnh | `image` (tự động) | mặc định — ảnh AI / Cairo vector + Ken Burns |
| biểu đồ | `chart` | số liệu, xu hướng, xếp hạng |
| composite | `composite` | vật thể tách nền chuyển động trên nền khác |
| vector | `vector` (Cairo) | dùng cairocffi vẽ illustration thay vì gen ảnh AI |

Cảnh `chart` và `composite` **không gen ảnh và không cần prompt** — pipeline tự
bỏ qua chúng ở bước `prompts` và `images`.

Cấu trúc spec đầy đủ cho cả ba: đọc `references/shot-types.md`.

## Hiệu ứng

- **Karaoke** (`karaoke.mode`): `highlight` chữ đổi màu đúng lúc đọc tới, hợp
  narration; `fill` màu quét ngang, hợp nhạc. Dùng ASS + libass nên burn trong
  một lượt encode, không vẽ từng frame.
- **LED** (`led.mode`): `flash` bật gắt rồi tắt dần; `pulse` hai nhịp mềm;
  `sweep` vệt sáng chạy vòng quanh viền. Overlay dựng một lần thành `led.mov`
  rồi dùng lại cho mọi cảnh.

Cả hai chi tiết trong `references/shot-types.md`.

## Quy tắc xử lý ảnh nền

Không dùng ảnh stock chung chung. Mỗi cảnh phải có ảnh liên quan trực tiếp:

| Tình huống | Nên dùng | Không nên |
|------------|----------|-----------|
| Đang đọc số liệu (GDP, FDI...) | **Chart** (line/bar) | Ảnh stock không liên quan |
| Nhắc tới quốc gia | 🏳️ Flag / bản đồ / map | Ảnh phố xá chung |
| So sánh 2 quốc gia | 🏳️ Cờ đôi, chia đôi màn hình | Một ảnh chung |
| Câu chuyện, cảm xúc | Ảnh thật từ sự kiện / bối cảnh mô tả | Pexels ngẫu nhiên |
| Scene mở/kết | Ảnh concept liên quan nhất | Nền đen trơn |

**Luật: scene có số liệu = chart bắt buộc. Scene không số = ảnh cờ/bản đồ/landmark liên quan. Cấm nền đen.**

### Ưu tiên render engine

**Dùng Cairo (cairocffi) trước, Pillow chỉ fallback.** Cairo cho vector illustration chất lượng cao hơn:

| Engine | Install | Chất lượng | Phù hợp |
|--------|---------|-----------|---------|
| `cairocffi` | `pip install cairocffi` | 🥇 Vector đẹp | Nhân vật, biểu tượng, gradient |
| `pillow` | `pip install pillow` | 🟡 Raster thường | Fallback khi không có Cairo |

### Xử lý font tiếng Việt

**Tất cả text phải có dấu đầy đủ.** Luôn kiểm tra font hỗ trợ:

```python
# Font hay dùng cho tiếng Việt
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
# DejaVu Sans hỗ trợ đầy đủ diacritics
```

## Khi tư vấn cho người dùng

Vài điều đáng nói ra vì chúng quyết định chất lượng nhiều hơn bản thân code:

**Style suffix là chữ ký của kênh.** `prompts.style_suffix` được dán cuối mọi
prompt. Đây là thứ giữ cho 50 ảnh trông như một video thay vì một đống ảnh rời.
Đổi nó là đổi cả look của kênh.

**Muốn tách nền chính xác thì đừng tách.** Khi người dùng tự viết prompt gen
ảnh vật thể, thêm "isolated on a plain flat background" rồi dùng
`method: "chroma"`. Nhanh hơn model 10 lần và chính xác hơn hẳn — không có gì
để tách thì không tách sai được.

**Chạy `review` trước `images`.** Dòng `BAD` là chỗ tốn tiền: cảnh 20 giây,
prompt trùng nhau, prompt đòi vẽ chữ. Sửa trước khi gen rẻ hơn nhiều.

**Xem lại `manifest.json` sau bước `prompts`.** Sửa prompt trong file rẻ hơn
gen 50 ảnh rồi mới phát hiện sai tông.

**`review` không dự đoán retention.** Nó chỉ soi cấu trúc. Khán giả có ở lại
hay không thì chỉ YouTube Analytics trả lời được — đừng để người dùng đọc điểm
số như lời tiên tri.

**Font phải đã cài trên máy render**, không phải tên font người dùng thích. Sai
tên thì libass âm thầm thay font khác và bề rộng dòng lệch hết.

## Số liệu tham khảo

Đo thật trên container Linux, 1920×1080@30fps, CPU không GPU:

| Việc | Thời gian |
|---|---|
| biểu đồ line 13 điểm × 2 series, 8s | ~18s |
| bar chart race 15 kỳ × 7 tên, 10s | ~18s |
| tách nền 1 ảnh bằng rembg | ~10s |
| composite 6s | ~22s |
| dựng overlay LED | 5–12s, có cache |
| burn phụ đề karaoke | một lượt encode, không đáng kể |

Ảnh tĩnh + Ken Burns nhanh hơn nhiều so với ba loại trên. Khi người dùng hỏi
tại sao chậm, nguyên nhân gần như luôn là chart/composite chứ không phải ảnh.

## Khi gặp lỗi

Đọc `references/troubleshooting.md`. Các lỗi hay gặp nhất: alignment coverage
thấp, ảnh gen fail một phần, ffmpeg lỗi filter, font không tìm thấy, bar race
chậm.
