# YouTube Video Clone: Giữ Nguyên Hình Ảnh, Thay Giọng TTS

## Khi nào dùng

User muốn "clone video" — tải YouTube video, **giữ nguyên hình ảnh gốc**, chỉ thay audio bằng giọng đọc TTS khác (VD: Nam Minh). KHÔNG render frame mới, KHÔNG AI video gen.

## Pipeline (phát hiện July 2026)

| Bước | Công cụ | Thời gian |
|------|---------|:---------:|
| 1. Tải video | `yt-dlp -f "best[height<=360]"` | 5-30s |
| 2. Lấy transcript | `youtube-transcript-api` | 5s |
| 3. Làm sạch script (xoá `[âm nhạc]`) | Python regex | <1s |
| 4. Tách chunk (700-800 chars/chunk) | Python re.split | <1s |
| 5. Gen TTS từng chunk | `edge-tts` CLI | ~3-5 phút |
| 6. Concat tất cả chunk | `ffmpeg concat` | 1s |
| 7. Tempo stretch cho khớp video | `ffmpeg atempo` | 5s |
| 8. Thay audio vào video | `ffmpeg -c:v copy -map` | 10-30s |
| 9. Upload | uguu.se curl | 5-30s |

**Tổng:** ~4-6 phút cho video 10 phút — **$0 phí**.

## Chi tiết

### 1-3. Tải + Transcript + Làm sạch
```bash
yt-dlp -f "best[height<=360]" --no-playlist -o "original.mp4" "URL"
python3 /path/to/fetch_transcript.py "URL" --language vi --text-only > raw.txt
```
```python
import re
cleaned = re.sub(r'\[âm nhạc\]', '', open("raw.txt").read())
cleaned = re.sub(r'\s+', ' ', cleaned).strip()
```

### 4. Tách chunk (700-800 chars)
Edge TTS Python API timeout trên Termux khi script >150 Vietnamese syllables (~700 chars). CLI edge-tts chịu được 700-800 chars mượt.
```python
sentences = re.split(r'(?<=[.!?])\s+', cleaned)
chunks = []; cur = ""
for s in sentences:
    if len(cur) + len(s) > 800:
        chunks.append(cur.strip()); cur = s
    else: cur += " " + s
if cur: chunks.append(cur.strip())
```

### 5-6. Gen TTS + Concat
```bash
for i in $(seq -w 1 ${#chunks[@]}); do
  edge-tts --voice vi-VN-NamMinhNeural --file "chunk_${i}.txt" --write-media "chunk_${i}.mp3"
done
for f in chunk_*.mp3; do echo "file '$PWD/$f'" >> concat_list.txt; done
ffmpeg -f concat -safe 0 -i concat_list.txt -c copy full_tts.mp3
```

### 7. Tempo stretch khớp video
```python
tts_dur = float(ffprobe("full_tts.mp3"))
vid_dur = float(ffprobe("original.mp4"))
ratio = tts_dur / vid_dur  # VD: 680.76/640.50 = 1.0629 (speed up)
```
```bash
ffmpeg -i full_tts.mp3 -filter:a "atempo=1.0629" -vn stretched_tts.mp3
```
atempo giới hạn [0.5, 2.0]; ngoài khoảng thì chain: `atempo=2.0,atempo=1.5`.

### 8. Replace audio
```bash
ffmpeg -y -i original.mp4 -i stretched_tts.mp3 \
  -c:v copy -c:a aac -map 0:v -map 1:a -shortest \
  -metadata title="Tựa đề (Nam Minh)" output.mp4
```

### 9. Upload
```bash
curl -s -F "files[]=@output.mp4" https://uguu.se/upload
```

## Pitfalls

- **edge-tts Python API timeout** >150 âm tiết trên Termux → dùng CLI, chunk 700-800 chars
- **atempo ngoài [0.5, 2.0]:** chain filter VD: `atempo=2.0,atempo=1.25`
- **Concat list cần đường dẫn tuyệt đối** (`$PWD/file.mp3`)
- **Video file gốc nên giữ lại** sau khi clone (có thể cần dùng lại)
- **Script 10-12 phút ≈ 2000+ từ** → 14-20 chunks, gen ~3-5 phút
