# Tin Tức Tiếng Việt — Pipeline Notes

## Giọng đọc
```bash
edge-tts --voice vi-VN-NamMinhNeural --file script.txt --write-media audio/voice.wav
```

## Align (whisper) với tiếng Việt
- Config: `cfg["align"]["language"] = "vi"`
- Model: tiny (đủ dùng, 79% match)
- Disk: large-v3 cần 3GB → dùng tiny/medium

## Ảnh nền cho tin tức
- Frame từ stock video bg1.mp4 (stock market) — có sẵn trên VPS
- Ảnh free từ Pexels (CC0)
- KHÔNG dùng FLUX trừ khi được cho phép

## Thời lượng
- Script ~300 từ = ~90-120 giây (Nam Minh đọc chậm hơn Jenny)
- Segment: ~10-13 scenes

## Logo
- Tiger_logo.png → colorkey → cutout_2x.png (240x240, nền trong suốt)
- Overlay: góc trên-phải, `overlay=W-w-25:25`
