# vox-story-free — Pipeline Reference

## Modules

| File | Source | Chức năng |
|------|--------|-----------|
| `pipeline/segment.py` | vox-story gốc | Cắt script thành scene theo câu |
| `pipeline/voice.py` | **Đã sửa** → edge-tts (thay ElevenLabs) |
| `pipeline/chart.py` | Gửi từ user | **Matplotlib animated chart** — line/bar/bar_race |
| `pipeline/cutout.py` | Gửi từ user | **Object cutout + composite** — rembg/chroma/grabcut |
| `pipeline/render.py` | **Đã sửa** → hỗ trợ chart + image segments |
| `pipeline/common.py` | vox-story gốc | Paths, config, manifest I/O |

## ffmpeg Patterns

### Final pass — overlay + subtitle + audio (trong 1 filter_complex)

```bash
# KHÔNG dùng -vf riêng — phải gộp vào -filter_complex
ffmpeg -i video.mp4 -i audio.mp3 -i logo_cutout.png \
  -filter_complex \
  "[0:v][2:v]overlay=W-w-15:15:enable='between(t,0,120)',\
   subtitles=subs.srt:force_style='FontSize=16,PrimaryColour=&H00FFFFFF,\
   OutlineColour=&H80000000,BorderStyle=3,Outline=1,MarginV=40'[v]" \
  -map "[v]" -map 1:a -c:v libx264 -crf 28 -preset ultrafast \
  -c:a aac -shortest -movflags +faststart final.mp4
```

### Logo cutout (nền trong suốt)

```bash
ffmpeg -i logo.png -vf "colorkey=0xFAFAFA:similarity=0.15:blend=0.1,\
  format=rgba,scale=120:120" -c:v png logo_cutout.png
```

## Pitfalls (lưu ý)

1. **-vf và -filter_complex** — không dùng cùng lúc cho cùng 1 stream
2. **Image naming** — FLUX gen `seg_01.png` (2 digits), manifest phải khớp
3. **subprocess import** — patch render.py cần thêm `import subprocess`
4. **Chart validation** — sửa check `if not s.get("image")` thành `and not s.get("chart")`
5. **faststart** — luôn thêm `-movflags +faststart` cho MP4 cuối
6. **VPS timeout** — chạy lại render, clip đã render được cache

## Branding

Logo hổ (tiger_cutout.png) overlay góc trên-phải, 120x120, nền trong suốt.
