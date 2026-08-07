# Patch align.py để lưu word timings (cần cho karaoke)

## Vấn đề
Karaoke ASS cần m["words"] trong manifest — từng chữ với start/end timings.
Align mặc định không lưu word timings vào manifest.

## Fix
Trong `pipeline/align.py`, tìm dòng:
```python
m["stats"].update({
```
Thêm NGAY TRƯỚC đó:
```python
m["words"] = [{ "w": t["s"], "s": t["start"], "e": t["end"] } for t in script]
```

## Kiểm tra
Sau khi chạy align, kiểm tra:
```bash
cd /root/vox-story && python3 -c "
import json; m=json.load(open('projects/<slug>/manifest.json'))
print('words:', len(m.get('words',[])))
print('first:', m['words'][0] if m.get('words') else 'MISSING!')
"
```

## Quy trình đầy đủ
1. segment → voice (edge-tts) → align (có patch) → karaoke → render
2. Xoá SRT cũ trước render nếu đã tồn tại
