# ffmpeg Patterns cho vox-story pipeline

## Final pass — overlay + subtitle + audio

```bash
# LUÔN gộp vào 1 filter_complex — KHÔNG dùng -vf riêng
ffmpeg -i video.mp4 -i audio.mp3 -i logo.png \
  -filter_complex \
  "[0:v][2:v]overlay=W-w-15:15:enable='between(t,0,120)',\
   subtitles=subs.srt:force_style='FontName=DejaVuSans,\
   FontSize=16,PrimaryColour=&H00FFFFFF,\
   OutlineColour=&H80000000,BorderStyle=3,Outline=1,\
   Shadow=0,MarginV=40'[v]" \
  -map "[v]" -map 1:a \
  -c:v libx264 -crf 28 -preset ultrafast \
  -c:a aac -shortest -movflags +faststart \
  final.mp4
```

## Colorkey — làm nền trong suốt cho logo

```bash
ffmpeg -i logo_input.png -vf \
  "colorkey=0xFAFAFA:similarity=0.15:blend=0.1,\
   format=rgba,scale=120:120" \
  -c:v png logo_cutout.png

## Frame extraction từ video (cho review/commentary)

```bash
# Download 720p
yt-dlp -f 136+140 --no-playlist -o "source_hd.mp4" "URL"

# 15 frame, mỗi 2 phút, 640x360
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
  t=$((i*120+60))
  ffmpeg -y -ss $t -i source_hd.mp4 -frames:v 1 -q:v 2 -s 640x360 \
    "source_$(printf '%02d' $i).jpg"
done
```

## Tempo — đồng bộ audio duration

```bash
ffmpeg -i input.mp3 -filter:a "atempo=0.94" output.mp3
```

## Lỗi thường gặp

| Error | Nguyên nhân | Fix |
|-------|-------------|-----|
| `-vf/-af/-filter and -filter_complex not together` | Cả -vf và filter_complex cho cùng stream | Gộp vào 1 filter_complex |
| `moov atom not found` | File chưa hoàn chỉnh | Thêm `-movflags +faststart` |
| `Cannot find color '$50,000+'` | $ trong drawtext | Dùng `textfile=` thay `text='...'` |
```

## Ken Burns effect (vox-story pipeline)

```python
MOVE_TYPES = ("zoom_in", "pan_right", "zoom_out", "pan_left")
# Luân phiên theo seg["idx"]
zp = f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps}"
```

## Concat clips (không re-encode)

```bash
ffmpeg -f concat -safe 0 -i clips.txt -c copy silent.mp4
```
