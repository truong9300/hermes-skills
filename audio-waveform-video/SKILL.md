---
name: audio-waveform-video
description: Tạo hiệu ứng "sóng nhạc" / audio visualizer chạy theo nhạc rồi ghép lên video, ảnh nền hoặc xuất ra file overlay nền trong suốt để kéo vào CapCut/Premiere. Dùng skill này bất cứ khi nào người dùng nhắc tới sóng nhạc, sóng âm, waveform, audio visualizer, music visualizer, phổ nhạc, spectrum, equalizer nhảy theo nhạc, thanh nhạc, vòng tròn nhạc, lyric video, video nhạc có hiệu ứng, hoặc muốn "làm video nhạc nhìn cho đã" — kể cả khi họ chỉ mô tả kết quả ("cho mấy cái cột nhảy theo beat ở dưới video") mà không gọi đúng tên kỹ thuật. Cũng dùng khi cần chèn visualizer vào pipeline video có sẵn (vox-story, faceless YouTube, TikTok funnel) hoặc khi hỏi filter showwaves/showfreqs/showspectrum/showcqt/avectorscope của ffmpeg.
---

# Audio Waveform Video

Biến audio thành hình ảnh động rồi ghép lên nền. Toàn bộ chạy bằng ffmpeg — không cần
After Effects, không cần render farm, và **sóng luôn khớp nhạc tuyệt đối** vì filter đọc
thẳng từ chính stream audio đó, không có chuyện lệch tiếng.

## Cách chạy nhanh nhất

```bash
python scripts/waveform.py --audio song.mp3 --bg cover.jpg --style bars --out out.mp4
```

Script tự dựng filtergraph, tự key nền đen thành trong suốt, tự canh vị trí, tự mux audio.
Thêm `--print-cmd` để chỉ in lệnh ffmpeg ra mà không chạy — dùng khi cần sửa tay hoặc
nhét vào pipeline khác.

Tham số hay dùng: `--color "#00E5FF"`, `--glow`, `--size 1080x1920`, `--pos center`,
`--bars 48`, `--bar-gap 0.2`, `--opacity 0.85`, `--preview 10`.

## Chọn style

| `--style`  | Nhìn ra sao | Hợp với |
|------------|-------------|---------|
| `bars`     | Cột EQ mập nhảy theo dải tần | Mặc định. Nhạc EDM/rap, TikTok, YouTube Shorts |
| `mirror`   | Sóng đối xứng trên–dưới quanh trục giữa | Music release, lyric video, nhìn "sang" nhất |
| `line`     | Một đường sóng liền mạch | Podcast, voiceover, video kể chuyện |
| `dots`     | Sóng dạng hạt li ti | Lo-fi, ambient, nền tối |
| `spectrum` | Dải phổ cuộn ngang nhiều màu | Nhạc không lời, video khoa học/tech |
| `cqt`      | Cột theo cao độ nhạc lý + sonogram | Piano, cover nhạc cụ, phân tích bài hát |
| `scope`    | Vòng Lissajous xoắn (cần stereo thật) | Nền tối, visual nghệ thuật |
| `ring`     | Sóng uốn thành vòng tròn quanh tâm | Ảnh bìa tròn ở giữa, podcast cover, avatar kênh |

`spectrum`, `cqt`, `scope` tự có bảng màu riêng nên `--color` không tác dụng — muốn đổi tông
thì dùng `hue`/`colorchannelmixer` (xem `references/recipes.md`).

## Quy trình nên theo

1. **Hỏi đúng 2 thứ nếu chưa có**: nền là gì (video sẵn / ảnh tĩnh / màu trơn) và khung hình
   nào (16:9 YouTube hay 9:16 TikTok). Đừng hỏi thêm — style và màu cứ chọn mặc định đẹp rồi
   cho họ xem, sửa sau nhanh hơn hỏi trước.
2. **Render preview 8–10 giây trước**: `--preview 10`. Một bài 4 phút ở 1080p mất vài phút
   render; đưa preview cho người dùng duyệt style/màu/vị trí rồi mới render full. Đây là bước
   hay bị bỏ qua nhất và cũng là bước tiết kiệm thời gian nhất.
3. **Render full** sau khi chốt, rồi trả file bằng `present_files`.

## Vị trí và vùng an toàn

`--pos auto` (mặc định) đặt `ring`/`scope` vào giữa, còn lại xuống đáy khung, cách mép
`--margin 80`px.

Với video dọc 9:16 cho TikTok/Shorts, UI của app che khoảng **20% dưới** và **10% trên**.
Đặt sóng ở đáy sẽ bị caption và nút Follow đè lên. Dùng:

```bash
--size 1080x1920 --pos "(W-w)/2,H*0.62" --viz-size 900x300
```

`--pos` nhận thẳng biểu thức overlay của ffmpeg (`W`,`H` là khung nền; `w`,`h` là sóng), nên
canh kiểu gì cũng được.

## Màu và độ nổi

- Sóng sáng trên nền tối luôn ăn hình hơn ngược lại. Nền sáng thì hạ `--opacity 0.7` và dùng
  màu đậm, đừng dùng trắng.
- `--glow` thêm quầng sáng mềm — làm sóng nổi hẳn trên nền video lộn xộn, đổi lại render chậm
  hơn ~30%. Với nền ảnh tĩnh phẳng thì thường không cần.
- Lấy màu từ chính ảnh bìa/branding kênh để video trông có chủ đích, đừng mặc định trắng.
- `bars` mặc định 64 cột, khe hở `--bar-gap 0.15`. Dưới 32 cột trông chậm chạp, trên 96 cột
  thành mảng đặc mất nhịp. Khe hở nhỏ (0.1–0.2) cho cảm giác EQ gọn gàng; 0.3–0.4 ra kiểu
  "thanh rời" thoáng hơn, hợp video dọc; `--bar-gap 0` là cột dính liền nhau như cũ.
  Khe hở được vẽ bằng `drawgrid` màu đen rồi bị key đi, nên nó là khoảng trống thật, thấy
  xuyên xuống nền chứ không phải vạch đen.

## Xuất overlay nền trong suốt

Khi người dùng dựng bằng CapCut / Premiere / DaVinci và chỉ cần **riêng lớp sóng**, xuất file
có alpha thật thay vì ghép sẵn:

```bash
# WebM/VP9 — nhẹ, CapCut và web đọc được
ffmpeg -i song.mp3 -filter_complex \
 "[0:a]showwaves=s=1200x300:mode=cline:rate=30:colors=0x00E5FF:draw=full,\
format=rgba,lumakey=threshold=0.015:tolerance=0.1:softness=0.06[v]" \
 -map "[v]" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 6M overlay.webm

# ProRes 4444 — nặng hơn nhiều nhưng Premiere/FCP/Resolve nuốt chắc chắn
... -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le overlay.mov
```

Kiểm tra alpha có thật không: `ffprobe -show_entries stream_tags` phải thấy `alpha_mode=1`
(WebM) hoặc pix_fmt `yuva444p*` (ProRes). ProRes 4444 nặng ~2MB/giây, nhắc trước cho người dùng.

## Những chỗ dễ sai

- **Nền đen phải key bằng `lumakey`, không phải `colorkey`.** `colorkey` cắt theo màu tuyệt đối
  nên xén luôn viền khử răng cưa của sóng, ra rìa lởm chởm. `lumakey=threshold=0.015:tolerance=0.1:softness=0.06`
  giữ viền mềm. Bắt buộc `format=rgba` ngay trước nó.
- **`rate` của showwaves phải bằng fps output.** Lệch là sóng giật hoặc trôi. Script tự đồng bộ;
  viết tay thì nhớ set cả `rate=` lẫn `-r`.
- **Phải `-map 0:a` ra output.** Filtergraph chỉ tiêu thụ audio để vẽ hình, nếu quên map thì
  video ra câm — lỗi này chiếm phần lớn ca "sao video không có tiếng".
- **`-pix_fmt yuv420p`** cho file cuối, không thì iPhone/Safari không phát được.
- **`showfreqs` vẽ cột mảnh như sợi tóc.** Muốn cột mập thì render ở chiều rộng nhỏ (= số cột)
  rồi phóng to bằng `scale=...:flags=neighbor`. Script làm sẵn qua `--bars`.
- **`scope` cần stereo thật.** File mono hoặc hai kênh giống hệt nhau chỉ ra một đường chéo.
- Ảnh nền phải có `-loop 1 -framerate <fps>` trước `-i`, không thì chỉ ra đúng 1 frame.

## Hiệu năng

1080p/30fps ~ realtime hoặc nhanh hơn với `--preset veryfast`. Mẹo cắt thời gian:

- `--preset veryfast --crf 23` cho bản nháp, `--preset medium --crf 20` cho bản đăng.
- `spectrum` và `cqt` nặng hơn `bars`/`line` rõ rệt vì phải chạy FFT liên tục.
- `ring` phải sinh bảng remap bằng Python trước khi render — với canvas lớn (>1600px) mất
  vài giây khởi động, đó là bình thường, không phải treo.
- Cần nhanh nữa thì đổi `-c:v libx264` sang `-c:v h264_nvenc` (NVIDIA) hoặc `h264_qsv` (Intel).

## Ghép vào pipeline có sẵn

Nếu đang làm trong `vox-story` hoặc pipeline video khác có `manifest.json`, chèn visualizer ở
**bước cuối cùng** — sau khi đã render xong video có subtitle/Ken Burns, lấy chính file đó làm
`--bg` và audio của nó làm `--audio-from-video`. Làm sớm hơn thì mỗi lần sửa phụ đề lại phải
render lại sóng.

## Tài liệu tham khảo

- `references/recipes.md` — công thức lệnh dán thẳng: TikTok 9:16, sóng quanh ảnh bìa tròn,
  karaoke bar, batch nhiều bài, đổi màu spectrum, tăng tốc bằng GPU.
- `references/ffmpeg-filters.md` — bảng tham số đầy đủ của showwaves / showfreqs /
  showspectrum / showcqt / avectorscope, và cách tự dựng filtergraph không cần script.
