# Final Pass Workaround — Khi render.py không hoàn thành

## Vấn đề
`python3.11 run.py render --slug <slug>` thường dừng ở "clips concatenated" (signal 15 timeout) mà **không chạy final pass** (audio + sub + logo).

## Lý do
- Concat step tạo `out/video_silent.mp4`, sau đó gọi ffmpeg để ghép audio + sub
- ffmpeg trên VPS 1-core chạy chậm → timeout
- Final pass chỉ được gọi 1 lần, không retry

## Workaround: Làm thủ công

Sau khi concat thành công, chạy thủ công:

```bash
# 1. Kiểm tra đã có final.mp4 chưa
ls -lh out/final.mp4
# Nếu chỉ ~4-8MB mà thiếu audio → chưa có final pass

# 2. Chạy thủ công (audio + logo + karaoke)
source /root/voxenv/bin/activate
ffmpeg -y -i out/final.mp4 \\
       -i audio/voice.wav \\
       -i /root/vox-story/projects/tiger/images/tiger_cutout_2x.png \\
  -filter_complex "[0:v][2:v]overlay=W-w-25:25:enable='between(t,0,999)'[vt]"
  -map "[vout]" -map 1:a \\
  -c:v libx264 -crf 28 -preset ultrafast -c:a aac -shortest -movflags +faststart \\
  out/<slug>_final.mp4
```

## Workaround 2: Render lại cả clips

Nếu cần render lại từ đầu (thay đổi image/chart mapping):

```bash
rm -f clips/*.mp4 out/final.mp4 out/video_silent.mp4
timeout 30 python3.11 run.py render --slug <slug>
# Lặp lại timeout 30s cho đến khi hoàn thành
```

## Kiểm tra kết quả

```bash
ffprobe -v error -show_entries stream=codec_type -of csv=p=0 out/<slug>_final.mp4 | sort -u
# Phải có: audio + video
# Nếu thiếu audio → final pass chưa chạy
```

## Log file

Khi chạy background, log được ghi ra file. Kiểm tra:
```bash
tail -20 /root/vox-story/build_<slug>.txt
```
