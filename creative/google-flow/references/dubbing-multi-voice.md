# Lồng tiếng đa nhân vật (dubbing kiểu Googirl) — pipeline chi tiết

Kiểm chứng 2026-08-07: video "Bạn Thân Cướp Người Yêu, Hóa Ra Là Nhà Thiết Kế Triệu Đô" — 40 panel, 90 dòng thoại, 7 giọng, 9:11, 720p, 176MB. User yêu cầu "giống lồng tiếng" sau khi nghiên cứu kênh Googirl Manga (@googirl_manga).

## Nguyên tắc

1 narrator (THOẠI) kể chuyển cảnh + mỗi nhân vật có giọng riêng + hội thoại qua lại thật. edge-tts tiếng Việt CHỈ có 2 giọng gốc → **biến tấu rate/pitch** để tách giọng (tai người phân biệt được pitch ±10-15Hz + tốc độ ±10%).

## Voice mapping đã dùng (tái sử dụng được)

| Nhân vật | Voice | rate | pitch | Tính cách |
|---|---|---|---|---|
| THOẠI (narrator) | vi-VN-NamMinhNeural | -8% | -10Hz | kể chuyện trầm |
| Nữ chính hiền | vi-VN-HoaiMyNeural | -6% | -5Hz | dịu dàng |
| Nữ phản diện the thé | vi-VN-HoaiMyNeural | +12% | +15Hz | kiêu, nhanh |
| Nam phụ trẻ | vi-VN-NamMinhNeural | +0% | +8Hz | hơi cao |
| Nam chính trầm ấm | vi-VN-NamMinhNeural | -10% | -15Hz | ấm áp |
| Quần chúng (ồ/vỗ tay) | vi-VN-HoaiMyNeural | +10% | +10Hz | náo nhiệt |

## Kịch bản format

```
### P1 — PROMPT:
<prompt tiếng Anh>

--- P1 — THOẠI:
THOẠI: Truyện tranh: bạn thân cướp người yêu...
LAN: Hôm nay phải may xong chiếc váy này mới được.
MAI: (nhìn Huy, nheo mắt) Chào anh... em là Mai, bạn thân của Lan.
```

- Dòng thoại: `NHÂN_VẬT: lời thoại` (tên VIẾT HOA, regex `^([A-ZÀ-ỸĂÂĐÊÔƠƯ\s]+):\s*(.*)$`); dòng không khớp → gán THOẠI.
- Ghi chú cảm xúc trong ngoặc `(khóc)` giữ nguyên trong text — edge-tts đọc tự nhiên hơn.

## parse.py — PITFALL QUAN TRỌNG

Dùng `re.split(r'--- P(\d+) — THOẠI:\n', text)` rồi xử lý cặp (panel, content) — **PHẢI cắt content tại `\n### P`** (prompt marker kế tiếp lọt vào content):

```python
content = blocks[i+1].split('\n### P')[0]
```

Thiếu bước này → content nuốt luôn `### P{N+1} — PROMPT:` + prompt text → số dòng phình từ 90 → 168, TTS đọc cả prompt (log thấy dòng "### P38 — PROMPT:" trong thoại). Phát hiện: đếm dòng `sum(len(v) for v in lines_map.values())` lệch với kỳ vọng.

## gen_tts.py

- 1 file mp3/dòng: `voice/p{panel}_l{line}.mp3`; retry 4 lần, sleep 0.8s giữa request (tránh rate-limit); file <5KB = hỏng.
- Lưu `durations.json`: `{"<panel>": [dur_ms_line1, dur_ms_line2, ...]}`.
- **PITFALL edge-tts validate nghiêm ngặt**: `rate='0%'` và `pitch='0Hz'` → `ValueError: Invalid rate/pitch '0%'` (regex `^[+-]\d+Hz$` cho pitch; rate tương tự cần dấu). PHẢI ghi `'+0%'` / `'+0Hz'`. Lỗi này fail từng dòng (retry hết 4 lần → THAT BAI, dòng đó mất), không làm crash cả lô — dễ bỏ sót. **Test 1 dòng trước khi chạy lô**, và cuối lô so sánh `voice/*.mp3` count với tổng dòng.

## build (render) — mix nhiều voice

- Panel duration = `sum(durations[panel])/1000 + PAD` (PAD ~1.2s); mốc toàn cục tích lũy; mỗi dòng có (start, dur) tuyệt đối.
- Clip: zoompan lẻ IN/chẵn OUT như pipeline review (xem multi-panel-render-pipeline.md).
- Mix: mỗi dòng = 1 input `-i voice/pXX_lYY.mp3` + filter `[k:a]adelay={start_ms}|{start_ms},apad[v{k}]`; rồi **amix chia nhóm ≤50 input** (ffmpeg giới hạn ~64) → amix các nhóm → volume 1.7 (bù normalize=0) → nhạc nền amix → `-shortest` + video làm input 0 (`0:v`).
- Với 40 panel × ~2-3 dòng = 90+ inputs → 2 nhóm amix là đủ.

## Flow hết credit → FLUX fallback

- Flow free hết hạn mức Nano Banana 2 sau ~130 ảnh/ngày → canvas hiện card "Không thành công — hết hạn mức... Hãy thử dùng một mô hình khác", extension queue đứng (xem SKILL.md mục credit limit).
- User duyệt FLUX cho ảnh còn lại: `image_generate(aspect_ratio="landscape", prompt=<prompt gốc>)` → `curl -sL -o panels/pXX.jpg <url>` (ảnh PNG ~1MB, 16:9) → build script bỏ qua panel đã tồn tại trong `panels/`.
- Lưu ý: ảnh FLUX khác phong cách nhẹ so với Flow (cùng prompt nhưng model khác) — báo user xác nhận nếu panel quan trọng.
