# Review Video With Data Charts

Khi review một video có số liệu (thu nhập, chi phí, tỷ lệ tiết kiệm...), PHẢI thêm chart phân tích.

## Pattern

1. **Xác định dữ liệu có thể so sánh** từ nội dung video gốc
2. **Tạo CSV 2 hàng** — mỗi hàng là 1 kịch bản (cao vs thấp, US vs Vietnam...)
3. **Gán chart vào scene tương ứng** trong manifest
4. **Xoá clip cũ** trước khi render (vì scene đổi từ image→chart)

## CSV Format

```csv
scenario,years_to_retire
"High earner (7% saved)",43
"Modest earner (55% saved)",12
```

## Chart Spec (trong setup.py)

```python
chart_spec = {
    "type": "bar",
    "data": "data/retire_data.csv",   # path relative to project dir
    "name": "scenario",               # column with labels
    "value": "years_to_retire",       # column with values
    "title": "Years to Retire by Savings Rate",
    "y_label": "Years",
    "hold_seconds": 1.5,              # pause on final state
    "value_format": "{:,.0f}"
}
```

## Gán vào manifest

```python
for s in m["segments"]:
    i = s["idx"]
    if i == 4:  # scene number from segment output
        s["chart"] = chart_spec
        s["image"] = None      # QUAN TRỌNG: bỏ image
```

## Render

```bash
rm -f projects/<slug>/clips/*.mp4          # xoá clips cũ
rm -f projects/<slug>/out/final.mp4
python3.11 run.py render --slug <slug>     # render lại từ đầu
```

## Lưu ý

- Chart scene sẽ không có Ken Burns (chart tự animate)
- Duration của chart scene lấy từ segment duration trong manifest
- Màu chart dùng theme mặc định: nền tối, grid xám, series vàng
- 13 segments tối đa → chỉ nên có 1-2 chart, phần còn lại là source frames
