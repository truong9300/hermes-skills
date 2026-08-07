# Tham số filter ffmpeg cho visualizer

Đọc file này khi cần dựng filtergraph tay (không dùng `scripts/waveform.py`), hoặc khi người
dùng đòi một kiểu sóng mà preset không có.

Mục lục: [Khung chung](#khung-chung) · [showwaves](#showwaves) · [showfreqs](#showfreqs) ·
[showspectrum](#showspectrum) · [showcqt](#showcqt) · [avectorscope](#avectorscope) ·
[Key nền & ghép](#key-nền-và-ghép) · [Biến tấu](#biến-tấu)

---

## Khung chung

Mọi filter visualizer đều nhận **audio** vào và nhả **video** ra. Xương sống luôn là:

```
[0:a] <filter visualizer> [viz0];
[viz0] format=rgba, lumakey=... [viz];
[bg][viz] overlay=x=...:y=... , format=yuv420p [out]
```

Rồi `-map "[out]" -map 0:a`. Bỏ `-map 0:a` là video câm.

Nếu audio còn phải dùng cho việc khác trong cùng graph (ví dụ vừa vẽ sóng vừa lọc EQ), tách
bằng `asplit`:

```
[0:a]asplit=2[a_viz][a_out];
[a_viz]showwaves=...[viz0];
```

---

## showwaves

Vẽ dạng sóng biên độ theo thời gian. Nhẹ nhất, hợp giọng nói.

| Tham số | Ý nghĩa | Giá trị nên dùng |
|---|---|---|
| `s` | kích thước khung sóng | `1728x270` cho 1080p |
| `mode` | `point` / `line` / `p2p` / `cline` | `cline` = đối xứng đẹp nhất, `line` = 1 đường |
| `rate` (`r`) | fps của sóng | **phải bằng fps output** |
| `n` | số mẫu audio mỗi frame | đừng set nếu đã set `rate` (loại trừ nhau) |
| `split_channels` | tách kênh L/R ra 2 dải | `0` cho gọn, `1` khi muốn khoe stereo |
| `colors` | màu từng kênh, ngăn bằng `\|` | `0x00E5FF` hoặc `0x00E5FF\|0xFF3D71` |
| `scale` | `lin` / `log` / `sqrt` / `cbrt` | `sqrt` khi nhạc nhỏ mà muốn sóng cao |
| `draw` | `scale` / `full` | `full` cho nét đậm, `scale` cho mảnh |

Lưu ý `mode=p2p` và `cline` mới cho cảm giác "sóng nhạc" đối xứng; `line` chỉ vẽ đường bao trên.

---

## showfreqs

Phổ tần số dạng cột — đây là cái người dùng hay gọi là "cột EQ nhảy theo nhạc".

| Tham số | Ý nghĩa | Giá trị nên dùng |
|---|---|---|
| `s` | kích thước | render nhỏ theo số cột rồi scale lên (xem dưới) |
| `mode` | `line` / `bar` / `dot` | `bar` |
| `ascale` | thang biên độ: `lin`/`sqrt`/`cbrt`/`log` | `log` |
| `fscale` | thang tần số: `lin`/`log` | `log` — tai người nghe theo log, để `lin` thì bass dồn hết về trái |
| `win_size` | cửa sổ FFT | `2048` cân bằng; `4096` mượt hơn nhưng phản ứng chậm |
| `win_func` | hàm cửa sổ | mặc định `hann` là ổn |
| `averaging` | làm mượt qua các frame | `1` nhảy giật theo beat, `4+` mượt lười |
| `colors` | màu | như showwaves |

**Mẹo cột mập:** `showfreqs=s=64x300:...` rồi `,scale=1600:300:flags=neighbor`. Render 64 px
ngang = đúng 64 cột, phóng to bằng nearest-neighbour nên cột vuông vức, không nhoè.

**Mẹo khe hở giữa các cột:** `showfreqs` không có tham số spacing. Cách gọn nhất là vẽ vạch
đen ngăn giữa các cột bằng `drawgrid`, rồi để `lumakey` phía sau xoá luôn vạch đen đó — khe hở
thành khoảng trống thật, nhìn xuyên xuống nền:

```
showfreqs=s=64x300:mode=bar:...,scale=1600:300:flags=neighbor,drawgrid=w=25:h=ih:t=4:c=black@1
```

`w` = bước lặp (chiều rộng ô = tổng chiều ngang ÷ số cột, ở đây 1600÷64 = 25), `t` = bề dày
vạch = chính là độ rộng khe hở. Phải đặt `h=ih` để không sinh thêm vạch ngang cắt ngang cột.
Trong script tương đương `--bar-gap` (tỷ lệ khe hở trên bước lặp).

---

## showspectrum

Sonogram cuộn — trục X là thời gian, Y là tần số, màu là cường độ.

| Tham số | Giá trị nên dùng |
|---|---|
| `slide` | `scroll` (cuộn phải sang trái), `replace`, `rscroll`, `fullframe` |
| `mode` | `combined` (gộp kênh) / `separate` |
| `color` | `intensity`, `rainbow`, `magma`, `green`, `fire`, `cool` |
| `scale` | `log` |
| `fscale` | `log` |
| `legend` | `0` (bỏ trục và nhãn — bật lên là lộ ngay video làm bằng ffmpeg) |
| `saturation` | `-10..10`, chỉnh độ rực |

Nặng CPU. Với video dài nên render preview trước.

---

## showcqt

Constant-Q transform: cột xếp theo **cao độ nhạc lý** chứ không theo tần số tuyến tính, nên
nhìn khớp với nốt nhạc thật. Kèm sonogram ở nửa trên.

| Tham số | Giá trị nên dùng |
|---|---|
| `s` | `1920x400` |
| `fps` | bằng fps output |
| `count` | `6` (số lần lấy mẫu mỗi frame — cao thì mượt, tốn CPU) |
| `bar_g` | gamma thanh, `2`–`4` |
| `sono_g` | gamma sonogram, `3` |
| `bar_v` / `sono_v` | biểu thức chỉnh độ cao/độ sáng, để mặc định |
| `basefreq` / `endfreq` | dải cao độ, mặc định đã phủ đủ |

Tự phối màu theo cao độ, `--color` vô nghĩa. Đây là style đẹp nhất cho video cover nhạc cụ.

---

## avectorscope

Vẽ tương quan kênh trái–phải. **Chỉ đẹp với stereo thật.**

| Tham số | Giá trị nên dùng |
|---|---|
| `mode` | `polar` (vòng tròn) / `lissajous` / `lissajous_xy` |
| `s` | vuông, ví dụ `600x600` |
| `rate` | bằng fps |
| `zoom` | `1.2`–`2.0` |
| `draw` | `line` (nối nét) / `dot` |
| `scale` | `cbrt` để phần nhỏ vẫn thấy |
| `rc`,`gc`,`bc`,`rf`,`gf`,`bf` | màu và tốc độ mờ dần của vệt |

---

## Key nền và ghép

Visualizer luôn nhả nền đen đặc. Ba cách xử lý, theo thứ tự nên ưu tiên:

1. **`lumakey`** — tốt nhất. Cắt theo độ sáng nên giữ được viền khử răng cưa:
   `format=rgba,lumakey=threshold=0.015:tolerance=0.10:softness=0.06`
   Nền video sáng mà thấy còn váng đen thì tăng `threshold` lên `0.05`.
2. **`blend=all_mode=screen`** — không cần key, nền đen tự biến mất theo toán học. Nhược điểm:
   hai lớp phải **cùng kích thước**, nên không đặt sóng lệch vị trí được, và sóng bị nền sáng
   làm nhạt màu.
3. **`colorkey=0x000000:0.01:0.1`** — chỉ dùng khi hai cách trên hỏng. Xén viền, ra rìa răng cưa.

Ghép: `overlay=x=(W-w)/2:y=H-h-80`. Trong biểu thức, `W`/`H` là khung nền, `w`/`h` là lớp sóng.
Dùng được cả biểu thức: `y=H*0.62`, `x=W-w-40`, hoặc theo thời gian `x='if(lt(t,3),-w,20)'`.

Chỉnh mờ toàn lớp: `colorchannelmixer=aa=0.75` (đặt **sau** lumakey).

---

## Biến tấu

**Glow / bloom**

```
[viz]split=2[v1][v2];
[v2]gblur=sigma=14:steps=2,colorchannelmixer=aa=0.85[blur];
[blur][v1]overlay=0:0[vizg]
```

**Đổi tông màu cho spectrum/cqt** (vốn không nhận `colors`)

```
,hue=h=200:s=1.4          # xoay bánh xe màu 200°
,colorchannelmixer=rr=0.2:rg=0.8:bb=1.2   # trộn kênh thủ công
```

**Lật sóng úp xuống**: `,vflip` · **Soi gương trái–phải**: `,hflip`

**Sóng dọc hai bên khung**: render ngang rồi `,transpose=1` (xoay 90° thuận kim đồng hồ).

**Uốn sóng thành vòng tròn**: cần bảng remap — dùng `--style ring` của script, logic sinh bảng
nằm trong `write_polar_maps()`.

**Ảnh bìa xoay như đĩa than**: `[cover]rotate=t*0.5:c=none:ow=rotw(0):oh=roth(0)` rồi overlay
vào giữa trước khi chồng lớp sóng lên.

**Đập theo beat (nền phóng to nhẹ)**: không có filter nào lấy được biên độ audio ra để lái
tham số video trong cùng một pass. Cách làm: dùng `ffprobe`/librosa dò beat trước, sinh biểu
thức `zoompan` theo timestamp, rồi mới render.
