# Debug Checklist — "Không có phụ đề"

Khi user báo "không thấy phụ đề":

## 1. Kiểm tra file sub tồn tại
```bash
ls -la projects/SLUG/out/subs.*
```
Cần có `subs.ass`. Nếu không có → chạy align + karaoke.

## 2. Kiểm tra SRT cũ
```bash
ls projects/SLUG/out/subs.srt
```
Nếu có → `rm -f projects/SLUG/out/subs.srt` — SRT sẽ chồng lên ASS gây nhầm lẫn.

## 3. Kiểm tra config
```bash
python3 -c "import json; cfg=json.load(open('config.json')); print('burn_subs:', cfg['render']['burn_subs'])"
```
Phải là `True`.

## 4. Kiểm tra ASS nội dung
```bash
grep 'Dialogue:' projects/SLUG/out/subs.ass | wc -l
```
Cần >0 dòng Dialogue.

## 5. Kiểm tra màu sắc
```bash
grep 'Style: Kara' projects/SLUG/out/subs.ass
```
PrimaryColour = `&H003DA3E8` (gold #E8A33D)  
SecondaryColour = `&H00FFFFFF` (white) hoặc `&H00000000` (black - invisible)

## 6. Render thủ công để debug

### Cách 1: subtitles= filter (cho SRT hoặc ASS thường)
```bash
ffmpeg -y -i out/final.mp4 -i audio/voice.wav -vf "subtitles=out/subs.ass" -c:v libx264 -preset ultrafast -crf 28 -c:a aac out/test_sub.mp4
```

### Cách 2: ass= filter (cho ASS karaoke — KHẮC PHỤC khi subtitles= không hiện)
```bash
ffmpeg -y -i out/final.mp4 -filter_complex "ass=out/subs.ass[v]" -map "[v]" -map 0:a out/test_ass.mp4
```

⚠ **Kinh nghiệm:** Trên một số phiên bản ffmpeg/VPS, `subtitles=` filter không render karaoke `\k` tags đúng cách. Dùng `ass=` filter ĐẢM BẢO karaoke highlighting hoạt động.

## 7. Kiểm tra font
```bash
fc-list | grep -i dejavu
```
Cần có DejaVu Sans. Nếu không → cài: `apt-get install fonts-dejavu-core`

## 8. Kiểm tra karaoke timing
```bash
grep -o '\\\\\\\\k[0-9]*' out/subs.ass | head -5
```
Phải có `\\kXXX` codes trong dialogue.

## 9. ⚠️ QUAN TRỌNG: ass= vs subtitles= filter
Trên một số phiên bản ffmpeg, `subtitles=` filter **KHÔNG render karaoke `\\k` tags đúng cách** — dẫn đến không thấy phụ đề hoặc không thấy hiệu ứng highlight.

Giải pháp: luôn dùng **`ass=`** filter cho ASS files thay vì `subtitles=`:

```bash
# SAI (thiếu \\k render):
-filter_complex "[0:v]subtitles=out/subs.ass[vout]"

# ĐÚNG:
-filter_complex "[0:v]ass=out/subs.ass[vout]"
```

Lưu ý: `ass=` filter **chỉ chấp nhận ASS files**, không dùng cho SRT. Kết hợp với filter_complex:

```bash
-filter_complex "[0:v][1:v]overlay=...:enable='...'[vt];[vt]ass=out/subs.ass[vout]"
```

## 7. Nguyên nhân thường gặp
| Triệu chứng | Nguyên nhân | Fix |
|:-----------|:------------|:----|
| Không thấy sub gì cả | burn_subs=False | Bật lên True |
| Chỉ thấy chữ trắng | SRT cũ chưa xoá | rm subs.srt |
| Chữ trắng + vàng | Karaoke bình thường | base_color=#000000 |
| Chữ quá nhỏ | Font size 16 | Tăng lên 48 |
