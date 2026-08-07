# Loại cảnh và hiệu ứng

Mục lục:
1. [chart — biểu đồ chạy animation](#chart)
2. [composite — tách nền ghép lên nền khác](#composite)
3. [karaoke — phụ đề tô màu theo giọng](#karaoke)
4. [led — viền sáng khi chuyển cảnh](#led)

---

## chart

Cảnh nào có khoá `chart` thì được **vẽ** thay vì gen ảnh, vẫn lấy `duration` từ
manifest nên animation khớp lời đọc theo cấu trúc.

```json
{
  "idx": 12,
  "duration": 11.4,
  "chart": {
    "type": "line",
    "data": "data/gold.csv",
    "x": "year",
    "series": ["gold", "sp500"],
    "title": "Gold vs S&P 500, 2000–2024",
    "y_label": "USD",
    "hold_seconds": 1.2,
    "value_format": "{:,.0f}",
    "annotations": [{ "x": 2008, "text": "Lehman" }]
  }
}
```

CSV đặt trong `projects/<slug>/data/`.

| type | CSV cần có | Dùng khi |
|---|---|---|
| `line` | `x` + một cột mỗi series | diễn biến theo thời gian |
| `bar` | `name,value` | so sánh tại một thời điểm |
| `bar_race` | `period,name,value` (long format) | thứ hạng có đảo thật sự |

Khoá riêng của `bar_race`: `top_n` (mặc định min(10, số tên)).

### Bảy quy tắc đã nằm trong code

1. **Trục cố định từ toàn bộ dataset** trước khi vẽ frame đầu. Trục tự giãn
   theo dữ liệu làm người xem mất phương hướng vì mọi thứ vừa chạy vừa co lại.
2. **Easing `easeInOutCubic`**, không bao giờ tuyến tính. Tuyến tính trông như
   máy.
3. **Nhãn ở đầu mút đường, bỏ hẳn legend.** Trên màn hình điện thoại không ai
   đọc được legend.
4. **Số chạy tăng cạnh đầu mút**, format qua `value_format`.
5. **Giữ yên `hold_seconds`** cuối cảnh. Con số cuối cần thời gian để đọng lại.
6. **Annotation mờ dần hiện ra** đúng lúc đường vẽ tới mốc đó.
7. **`bar` mọc so le** chứ không đồng loạt.

Ngoài ra: `bar_race` chỉ đáng làm khi thứ hạng thật sự đảo. Không đảo thì nó
chỉ là bảng số biết nhúc nhích — biểu đồ tĩnh còn hơn.

Frame được pipe thẳng vào ffmpeg dưới dạng RGBA thô, không sinh PNG trung gian.

Đổi màu: sửa `THEME` đầu `pipeline/chart.py`, hoặc thêm `chart_theme` vào
`config.json`, hoặc `theme` riêng trong spec từng biểu đồ.

---

## composite

Tách một vật thể ra khỏi ảnh rồi cho nó chuyển động trên ảnh nền khác.

Tách riêng:

```bash
python run.py cutout --slug <slug> --src raw/car.png
# → projects/<slug>/cutouts/car.png
```

| method | Dùng khi | Ghi chú |
|---|---|---|
| `rembg` | ảnh bất kỳ, nền phức tạp | model U2Net 176MB tải lần đầu, ~10s/ảnh |
| `chroma` | ảnh tự gen trên nền phẳng | tức thì, chính xác hơn hẳn |
| `grabcut` | cần chỉ định vùng | phải truyền `--bbox x0,y0,x1,y1` |

**Mẹo quan trọng:** khi tự viết prompt gen ảnh vật thể, thêm "isolated on a
plain flat background" rồi dùng `chroma`. Không model nào tách chính xác bằng
việc ngay từ đầu không có gì để tách.

Ghép vào manifest:

```json
{
  "idx": 18,
  "duration": 9.2,
  "composite": {
    "background": "images/img_0018.png",
    "source": "raw/car.jpg",
    "scale": 0.46,
    "position": [0.55, 0.66],
    "motion": "parallax_in",
    "shadow": true,
    "match_tone": 0.35
  }
}
```

Dùng `"object": "cutouts/car.png"` thay `source` nếu đã có PNG trong suốt sẵn.
Nếu dùng `source`, pipeline tự tách và cache lại.

Năm kiểu chuyển động: `parallax_in`, `parallax_out`, `drift_left`,
`drift_right`, `float`.

### Ba thứ chống hiệu ứng "dán sticker"

1. **Nền và vật thể chuyển động khác nhau.** Nền zoom 6%, vật thể zoom 14%.
   Mắt đọc ra chiều sâu thay vì thấy một miếng dán. Đây là cả bí quyết, và nó
   miễn phí.
2. **Xói viền 1px trước khi làm mềm.** Ăn hết quầng màu nền cũ bám ở mép. Bỏ
   bước này là lý do phần lớn cutout trông rẻ tiền.
3. **Bóng đổ mềm + cân sáng theo nền** (`match_tone`, 0 tới 1).

---

## karaoke

Chữ sáng lên theo giọng đọc. Chạy sau `align`.

```bash
python run.py karaoke --slug <slug>     # → out/subs.ass
python run.py render  --slug <slug>     # tự burn subs.ass
```

| mode | Hiệu ứng | Hợp với |
|---|---|---|
| `highlight` | chữ đổi màu đúng lúc được đọc | narration — rõ, dễ đọc |
| `fill` | màu quét ngang qua từng chữ | karaoke thật, nhạc |

```json
"karaoke": {
  "enabled": true,
  "mode": "highlight",
  "font": "DejaVu Sans",
  "size": 54,
  "bold": true,
  "base_color": "#FFFFFF",
  "highlight_color": "#E8A33D",
  "outline_color": "#000000",
  "outline": 3.0,
  "box": false,
  "margin_v": 90,
  "margin_h": 160,
  "max_words": 7,
  "max_seconds": 3.5,
  "uppercase": false
}
```

Font phải **đã cài trên máy render**. Sai tên thì libass âm thầm thay font khác
và bề rộng dòng lệch hết — bước `karaoke` có cảnh báo sẵn nếu không tìm thấy.

Kiểm chứng bằng đếm pixel trong một cue (`highlight`, cue chạy 1,31→4,13s):

| t | cam (đã đọc) | trắng (chưa đọc) |
|---|---|---|
| 1,4 | 444 | 9 671 |
| 2,4 | 4 804 | 4 844 |
| 3,4 | 8 451 | 752 |
| 3,9 | 9 132 | 0 |

Tổng luôn ~9 600 — chữ không mất đi, chỉ đổi màu dần.

---

## led

Khung chữ nhật phát sáng bao quanh màn hình, loé lên mỗi lần cắt cảnh.

Overlay dựng **một lần cho cả dự án** thành `led.mov` (QuickTime RLE, alpha
thật), rồi phủ lên đầu mỗi cảnh. Một lần vẽ, dùng lại 60 lần. Áp dụng cho cả ba
loại cảnh.

```json
"led": {
  "enabled": true,
  "mode": "flash",
  "duration": 0.55,
  "color": "#E8A33D",
  "thickness": 8,
  "inset": 0,
  "glow": 26,
  "intensity": 1.0,
  "sweep_width": 0.14,
  "sweep_base": 0.22,
  "first_shot": false
}
```

| mode | Hiệu ứng |
|---|---|
| `flash` | bật gắt lúc cắt rồi tắt dần — đọc ra như một cú cắt dựng |
| `pulse` | hai nhịp mềm — hợp video chậm |
| `sweep` | một vệt sáng chạy vòng quanh viền |

Tắt riêng cho một cảnh: `"led": false` trong segment đó.

**Envelope quan trọng hơn màu.** Đèn sáng lên chậm bằng lúc tắt thì trông như
lỗi render. Cú cắt thật có attack gắt và đuôi dài — `flash` lên đỉnh trong
0,08s rồi tắt theo hàm mũ.

Đo trên video test (nền tối, cắt tại 8s/15s/23s/30s/38s):

| t | độ sáng viền |
|---|---|
| 7,9 | 10,3 |
| **8,05** | **65,0** ← cắt |
| 8,3 | 13,9 |
| 9,0 | 9,3 |
| **15,05** | **70,1** ← cắt |

Vùng giữa khung hình luôn bằng 0 — quầng sáng không lem vào giữa ảnh.

Cảnh 1 mặc định không có viền vì chưa có gì để "chuyển".

`intensity` trên 1.0 làm lõi viền cháy trắng. Đó là chủ ý (giống LED thật),
nhưng với ngách tối màu như History/Mystery thì 0.7–0.8 hợp tông hơn.

Cache theo cấu hình — chỉ dựng lại khi đổi màu/độ dày/mode/độ phân giải.
