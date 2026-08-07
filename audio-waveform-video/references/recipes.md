# Công thức dán thẳng

Mỗi công thức đều đã chạy được. Đổi tên file đầu vào rồi chạy.

---

## 1. TikTok / Shorts 9:16 — cột EQ tránh vùng UI

```bash
python scripts/waveform.py \
  --audio song.mp3 --bg cover.jpg \
  --style bars --bars 48 --bar-gap 0.25 --color "#FF3D71" --glow \
  --size 1080x1920 --viz-size 900x320 --pos "(W-w)/2,H*0.60" \
  --out tiktok.mp4
```

Caption và nút Follow của TikTok chiếm ~20% dưới, `H*0.60` đặt sóng ngay trên vùng đó.
Khung dọc hẹp nên để ít cột và khe hở rộng hơn (`--bars 48 --bar-gap 0.25`), 64 cột dính liền
trên chiều ngang 1080px sẽ bết thành một mảng.

---

## 2. Video ra nhạc — ảnh bìa + sóng đối xứng neon

```bash
python scripts/waveform.py \
  --audio track.wav --bg artwork.jpg \
  --style mirror --color "#00E5FF" --glow \
  --size 1920x1080 --viz-size 1600x300 --margin 120 \
  --crf 18 --out release.mp4
```

---

## 3. Sóng vòng tròn quanh ảnh bìa tròn

Script lo phần vòng sóng; ảnh bìa tròn ghép thêm ở lớp giữa:

```bash
# Bước 1: cắt ảnh bìa thành hình tròn
ffmpeg -y -i cover.jpg -vf "scale=520:520,format=rgba,\
geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte(hypot(X-260,Y-260),260),255,0)'" circle.png

# Bước 2: nền màu + ảnh tròn ở giữa
ffmpeg -y -f lavfi -i "color=c=0x0B0B12:s=1920x1080:d=1" -i circle.png \
  -filter_complex "[0][1]overlay=(W-w)/2:(H-h)/2" -frames:v 1 bg_ring.png

# Bước 3: uốn sóng thành vòng quanh nó
python scripts/waveform.py --audio song.mp3 --bg bg_ring.png \
  --style ring --color "#FFD166" --viz-size 900x900 --out ring.mp4
```

---

## 4. Chèn sóng vào video đã dựng sẵn

```bash
python scripts/waveform.py \
  --audio-from-video final_cut.mp4 --bg final_cut.mp4 \
  --style line --color "#FFFFFF" --opacity 0.8 \
  --pos bottom --margin 60 --out final_wave.mp4
```

Dùng cho bước cuối của pipeline vox-story / faceless YouTube: nền đã có phụ đề và Ken Burns,
chỉ chồng thêm lớp sóng.

---

## 5. Podcast — nền tĩnh, sóng thoại chạy ngang

```bash
python scripts/waveform.py \
  --audio ep01.mp3 --bg "#12141C" \
  --style line --color "#7DD3FC" --size 1920x1080 \
  --viz-size 1700x220 --pos center --preset veryfast --crf 23 \
  --out ep01.mp4
```

Podcast dài 1–2 tiếng: `--preset veryfast --crf 23` là đủ, chênh lệch chất lượng không thấy được
trên nền phẳng mà render nhanh hơn nhiều lần.

---

## 6. Overlay nền trong suốt cho CapCut / Premiere

```bash
# WebM/VP9 — nhẹ, CapCut mobile + web đọc được
ffmpeg -y -i song.mp3 -filter_complex \
"[0:a]showfreqs=s=64x300:mode=bar:ascale=log:fscale=log:win_size=2048:averaging=1:colors=0x00E5FF,\
scale=1600:300:flags=neighbor,format=rgba,\
lumakey=threshold=0.015:tolerance=0.1:softness=0.06[v]" \
 -map "[v]" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 6M -auto-alt-ref 0 overlay.webm

# ProRes 4444 — Premiere / FCP / Resolve chắc chắn nuốt được (~2MB/giây)
ffmpeg -y -i song.mp3 -filter_complex \
"[0:a]showwaves=s=1600x300:mode=cline:rate=30:colors=0x00E5FF:draw=full,\
format=rgba,lumakey=threshold=0.015:tolerance=0.1:softness=0.06,format=yuva444p10le[v]" \
 -map "[v]" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le overlay.mov
```

Kiểm tra alpha thật: `ffprobe -show_entries stream_tags overlay.webm` phải thấy `alpha_mode=1`.

---

## 7. Karaoke bar — cột đầy dần từ trái sang

Không có filter riêng; ghép progress bar bằng `drawbox` với chiều rộng theo `t`:

```bash
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 song.mp3)
ffmpeg -y -loop 1 -framerate 30 -i cover.jpg -i song.mp3 -filter_complex \
"[0:v]scale=1920:1080,fps=30[bg];\
[1:a]showfreqs=s=64x260:mode=bar:ascale=log:fscale=log:colors=0xFFFFFF,\
scale=1720:260:flags=neighbor,format=rgba,lumakey=0.015:0.1:0.06[viz];\
[bg][viz]overlay=(W-w)/2:H-h-140[v1];\
[v1]drawbox=x=100:y=ih-70:w='(iw-200)*t/$DUR':h=8:color=0x00E5FF@0.9:t=fill[out]" \
 -map "[out]" -map 1:a -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest karaoke.mp4
```

Cạm bẫy: trong `drawbox` phải dùng `iw`/`ih` chứ **không** phải `W`/`H` (chỉ `overlay` mới hiểu
`W`/`H`), và `drawbox` không có biến `n` — chỉ có `t` tính bằng giây.

---

## 8. Batch cả thư mục nhạc

```bash
for f in music/*.mp3; do
  name=$(basename "$f" .mp3)
  python scripts/waveform.py --audio "$f" --bg cover.jpg \
    --style bars --color "#00E5FF" --preset veryfast \
    --out "out/${name}.mp4"
done
```

---

## 9. Tăng tốc bằng GPU

Lấy lệnh ra rồi đổi encoder:

```bash
python scripts/waveform.py ... --print-cmd | sed 's/libx264/h264_nvenc/; s/-crf 20/-cq 23/' | bash
```

`h264_nvenc` cho NVIDIA, `h264_qsv` cho Intel iGPU, `h264_videotoolbox` cho Mac. Phần vẽ sóng
vẫn chạy CPU — GPU chỉ tăng tốc khâu nén, thường rút 2–4× tổng thời gian ở 1080p.

---

## 10. Đổi bảng màu cho spectrum

`spectrum`/`cqt` không nhận `--color`. Lấy lệnh ra rồi chèn `hue` vào sau filter:

```bash
python scripts/waveform.py --audio s.mp3 --bg c.jpg --style spectrum --print-cmd \
 | sed 's/\[viz0\]format=rgba/[viz0]hue=h=210:s=1.3,format=rgba/' | bash
```

Hoặc đổi thẳng `color=intensity` thành `color=magma` / `fire` / `cool` / `rainbow`.
