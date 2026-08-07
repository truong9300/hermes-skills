# Chi tiết từng bước

Mục lục:
1. [segment](#1-segment) — cắt script thành cảnh
2. [prompts](#2-prompts) — style bible + image prompt
3. [voice](#3-voice) — voiceover
4. [align](#4-align) — forced alignment, bước quan trọng nhất
5. [karaoke](#5-karaoke) — phụ đề tô màu
6. [review](#6-review) — chấm điểm cấu trúc
7. [images](#7-images) — gen ảnh song song
8. [render](#8-render) — dựng video
9. [Cấu trúc manifest.json](#cấu-trúc-manifestjson)
10. [config.json](#configjson)

---

## 1. segment

Cắt `script.txt` tại **ranh giới câu**, gom thành cảnh khoảng 10 giây.

Không bao giờ cắt giữa câu. Khoảng ngắt của giọng đọc chính là thứ khiến việc
đổi ảnh trông có chủ đích thay vì ngẫu nhiên — cắt giữa câu là hỏng ngay hiệu
ứng đó.

Câu quá dài (≥ `max_seconds`) được cho hẳn một cảnh riêng. Cảnh quá ngắn
(< `min_seconds`) bị gộp vào cảnh liền trước cùng chương, để không có ảnh nào
loé qua.

Ngắt chương bằng một dòng chỉ chứa `---`.

Ước lượng độ dài dùng `words_per_second` (mặc định 2.5 ≈ 150 từ/phút). Đây chỉ
là ước lượng để chia cảnh; con số thật đến từ bước `align`.

## 2. prompts

Hai lượt gọi Anthropic API:

**Lượt 1 — style bible.** Đọc toàn bộ script một lần, rút ra thời đại, palette,
ánh sáng, và các thực thể lặp lại kèm mô tả cố định để tái sử dụng nguyên văn.
Lưu vào `manifest.style_bible`.

**Lượt 2 — viết prompt theo lô.** Style bible được nhét vào mọi lô. Đây là thứ
giữ cho ảnh nhất quán; thiếu nó thì mỗi ảnh một style.

Luật cứng nằm trong `config.prompts.hard_rules`, mặc định gồm: không vẽ mặt
người thật cụ thể, không logo, không chữ đọc được, không đồ vật hiện đại trừ
khi script đặt ở hiện tại, ưu tiên không khí và bối cảnh hơn cận mặt người.
Lý do vừa là mô hình vẽ chữ rất tệ, vừa là rủi ro bản quyền và chính sách.

Mỗi prompt phải nhắc lại thời đại, địa điểm, ánh sáng — mô hình gen ảnh không
có trí nhớ giữa các lần gọi.

Bỏ qua cảnh `chart` và `composite`.

## 3. voice

Render giọng đọc thành **một file duy nhất**.

Đây là chỗ nhiều người làm sai: TTS từng cảnh riêng khiến mỗi clip reset nhịp
thở của giọng và pacing trôi dần. Pipeline chỉ chia nhỏ khi vượt giới hạn ký
tự, và mỗi khúc được đưa văn bản liền kề (`previous_text` / `next_text`) để
giọng giữ được prosody qua mối nối.

Các khúc được nối bằng ffmpeg concat thành `audio/voice.wav`.

## 4. align

**Bước quan trọng nhất.** Đây là thứ xoá toàn bộ thao tác khớp tay.

Ta đã biết chính xác từng chữ (ta viết script), nên không tin chính tả của máy
nhận dạng — chỉ mượn *timeline* của nó:

1. `faster-whisper` transcribe với `word_timestamps=True`
2. Chuẩn hoá token cả hai phía (bỏ dấu câu, lowercase)
3. `difflib.SequenceMatcher` khớp token script với token nhận dạng
4. Chữ nhận sai trở thành lỗ hổng → nội suy tuyến tính
5. Ranh giới cảnh = trung điểm giữa chữ cuối cảnh trước và chữ đầu cảnh sau

Bước 5 đảm bảo các cảnh **liền nhau, không hở, không chồng** — điều kiện bắt
buộc để concat clip không lệch frame.

Test với 6% chữ bị mất và 8% nhận sai: khớp 83% token, timeline phủ đúng độ
dài audio.

Đầu ra:
- `start` / `end` / `duration` cho từng cảnh trong manifest
- `manifest.words` — timestamp từng chữ, dùng cho bước karaoke
- `out/subs.srt` — cue cắt theo dấu câu

Nếu coverage < 60% thì có cảnh báo. Nguyên nhân gần như luôn là `voice.wav`
không phải bản đọc của script này.

Model `large-v3` chậm trên CPU. Đổi sang `medium` gần như không đổi độ chính
xác timing, vì ta chỉ dùng timeline chứ không dùng chữ.

## 5. karaoke

Sinh `out/subs.ass` từ `manifest.words`. Timing đã có sẵn nên bước này thuần
định dạng, không đoán gì.

Dùng ASS + libass thay vì vẽ từng frame: libass tô màu ngay bên trong ffmpeg,
một lượt encode. Video 10 phút mất vài giây thay vì vài phút PIL composite.
Đánh đổi là mất các hiệu ứng phức tạp như chữ nảy hay phóng to.

Trong ASS karaoke, `SecondaryColour` là màu chưa đọc tới và `PrimaryColour` là
màu đã đọc — nên `highlight_color` được ghi vào Primary.

**Chi tiết dễ sai:** khoảng lặng trước một chữ được tính vào chữ đó. Nếu tính
vào chữ trước thì highlight nhảy sớm mỗi khi người đọc ngắt hơi, nhìn là thấy
sai nhịp.

`render` tự ưu tiên `subs.ass` khi `karaoke.enabled` bật, không có thì quay về
`subs.srt`.

## 6. review

Đọc cấu trúc chứ không đọc pixel, nên tức thì và miễn phí. Chạy sau `align`,
trước `images`.

| Mục | Bắt lỗi |
|---|---|
| hook | số từ trong 15 giây đầu (>42 là dài), câu mở >20 từ |
| pacing | cảnh >18s, cảnh <4s, cảnh đều tăm tắp như máy đếm nhịp |
| rhythm | câu trung bình >22 từ, câu dài dần về cuối |
| structure | một chương chiếm >40% thời lượng |
| visuals | prompt trùng nhau (Jaccard ≥0.62), prompt quá mỏng, prompt đòi vẽ chữ/logo |
| subtitles | cue >20 ký tự/giây |
| motion | hai cảnh liền nhau cùng kiểu chuyển động |

Kết quả ra console và `out/review.md`. Điểm số là checklist tiền bay, không
phải dự đoán retention.

Ngưỡng nằm ở đầu `pipeline/review.py`. Video sleep/long-form nên nới
`SHOT_TOO_LONG` vì cảnh chậm ở đó là chủ đích.

## 7. images

Gọi API song song, mặc định 6 luồng.

Resumable: ảnh đã có trên đĩa thì bỏ qua, nên lần chạy lỗi chỉ tốn đúng mấy ảnh
hỏng. Gen lại riêng vài cảnh:

```bash
python run.py images --slug <slug> --only 34,41
```

Hoặc xoá file ảnh đó rồi chạy lại.

Seed lưu trong manifest — sửa prompt mà giữ seed thì bố cục gần như cũ.

Ba provider: `fal` (Flux, mặc định), `replicate` (Flux), `vertex` (Imagen).
Khoá API được kiểm tra ở luồng chính trước khi spawn worker, vì `SystemExit`
ném trong thread con sẽ bị nuốt mất và trông như lỗi chung chung.

Bỏ qua cảnh `chart` và `composite`.

## 8. render

Mỗi ảnh thành một clip riêng với một chuyển động Ken Burns, luân phiên
zoom in / pan phải / zoom out / pan trái theo `idx % 4`.

Render từng clip thay vì một `filter_complex` khổng lồ: hỏng thì mất một cảnh
chứ không mất cả video, và render lại cảnh 34 là chuyện tức thì.

Ảnh được upscale 2× trước khi `zoompan`. Bỏ bước này thì chuyển động bị giật
từng nấc thấy rõ.

Sau đó: concat không re-encode → lượt cuối mix audio, nhạc nền −20dB, burn phụ
đề.

Cảnh `chart` và `composite` được vẽ bởi module riêng nhưng vẫn ra file clip
cùng định dạng, nên concat không phân biệt.

---

## Cấu trúc manifest.json

```json
{
  "slug": "roanoke",
  "style_suffix": "painterly documentary illustration, ...",
  "style_bible": { "era": "...", "palette": "...", "recurring": [...] },
  "segments": [
    {
      "idx": 1,
      "chapter": 1,
      "text": "In August 1590, a ship anchored off the coast.",
      "words": 9,
      "est_seconds": 3.6,
      "prompt": "weathered wooden palisade at dusk, ...",
      "seed": 1428773991,
      "image": "img_0001.png",
      "start": 0.0,
      "end": 9.42,
      "duration": 9.42
    }
  ],
  "words": [ { "w": "In", "s": 0.0, "e": 0.27, "seg": 1 } ],
  "stats": { "segments": 6, "words": 193, "review_score": 79 }
}
```

Khoá tuỳ chọn trên segment: `chart`, `composite`, `led: false`.

## config.json

| Khoá | Ý nghĩa |
|---|---|
| `segment.target_seconds` | độ dài cảnh mục tiêu; 10s an toàn, dưới 6s thành nhấp nháy |
| `prompts.style_suffix` | dán cuối mọi prompt — chữ ký của kênh |
| `prompts.hard_rules` | luật cứng đưa vào mọi lô |
| `voice.voice_id` | ElevenLabs voice ID, bắt buộc điền |
| `align.model` | `large-v3` chính xác nhất, `medium` nhanh hơn nhiều |
| `images.provider` | `fal` / `replicate` / `vertex` |
| `images.concurrency` | 6 hợp lý; cao hơn dễ dính rate limit |
| `render.ken_burns_amount` | 0.10 = zoom 10%; trên 0.15 bắt đầu chóng mặt |
| `render.music` | đường dẫn nhạc nền, rỗng thì bỏ qua |
| `karaoke.*` | xem `shot-types.md` |
| `led.*` | xem `shot-types.md` |
