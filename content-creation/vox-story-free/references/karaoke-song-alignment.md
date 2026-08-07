# Karaoke Song — Whisper Alignment + ASS Render

Khi làm video karaoke từ bài hát (có nhạc nền), timing từ Whisper rất quan trọng.

## Vấn đề

Whisper (model tiny) chỉ match ~36% cho Vietnamese singing. Cần model medium/large cho accuracy cao hơn.

## Quy trình (dùng karaoke-video-2 skill)

### 1. Chuẩn bị

```bash
# Cài openai-whisper (cần cho timing)
pip install openai-whisper
```

### 2. Align lyrics với audio

```bash
cd /root/karaoke
python3.11 align_lyrics.py --audio song.mp3 --lyrics lyrics.lrc --out aligned.lrc
```

`align_lyrics.py`:
- Dùng Whisper word-level timestamps
- Fuzzy-match transcription vs original lyrics
- Giữ nguyên lời gốc, chỉ lấy timing
- Output .lrc với timestamps thực

### 3. Render video

```bash
python3.11 karaoke_video.py \
  --audio song.mp3 \
  --lyrics aligned.lrc \
  --bg-preset 8 \
  --out karaoke.mp4 \
  --font 'DejaVu Sans' \
  --font-size 72 \
  --highlight-color '#E8A33D' \
  --crf 28
```

## Nếu không cài được openai-whisper (torch chiếm nhiều disk)

Dùng pipeline `vox-story` với segment thủ công:

```bash
# Tạo project
mkdir -p projects/<slug>/{audio,images,data,clips,out}
cp song.mp3 projects/<slug>/audio/voice.wav

# Tạo script (1 dòng = 1 lyric)
# Chạy segment thủ công (xem segment_karaoke.py pattern)
python3.11 run.py align --slug <slug>
python3.11 run.py karaoke --slug <slug>

# Render với background
ffmpeg -f lavfi -i "color=size=1920x1080:rate=24:color=#1a1a2e" -t 257 \
  -c:v libx264 -preset ultrafast -crf 28 out/background.mp4
ffmpeg -i out/background.mp4 -i audio/voice.wav \
  -vf "ass=out/subs.ass" -c:v libx264 -preset ultrafast -crf 28 \
  -c:a aac -shortest out/final.mp4
```

## Render tốc độ (ultrafast cho karaoke)

Với bài hát 4-5 phút:
- `-preset ultrafast -crf 28 -r 24`: ~5-10 phút render (VPS 1 core)
- `-preset medium -crf 18`: ~15-30 phút (quá chậm)

Luôn dùng ultrafast cho karaoke. Chất lượng vẫn đủ tốt cho lyric video.
