# MC nữ vẽ bằng Cairo — style ABTC giá $0

User xác nhận: scene nền đơn sắc/Cairo cần có **nhân vật MC** ("có hình ảnh đối tượng kiểu MC nữa thì hay hơn") — 8 scene đều có MC nữ đứng cạnh/giữa thì đạt.

## Hàm vẽ MC nữ (cairocffi) — đã chạy OK

```python
import cairocffi as cairo, math

def draw_female_mc(ctx, x, y, scale=1.0):
    """MC nữ: blazer navy, áo trắng, tóc đen, khuyên tai vàng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    # Blazer navy
    ctx.set_source_rgb(0.15, 0.18, 0.35)
    ctx.move_to(-30, 10); ctx.line_to(-25, 80); ctx.line_to(25, 80); ctx.line_to(30, 10)
    ctx.close_path(); ctx.fill()
    # Cổ áo trắng
    ctx.set_source_rgb(1, 1, 1)
    ctx.move_to(-8, 10); ctx.line_to(-5, 25); ctx.line_to(5, 25); ctx.line_to(8, 10)
    ctx.close_path(); ctx.fill()
    # Đầu + tóc đen
    ctx.set_source_rgb(0.1, 0.1, 0.15)
    ctx.arc(0, -10, 22, 0, 2*math.pi); ctx.fill()
    ctx.arc(0, -10, 20, 0.1, math.pi-0.1); ctx.fill()   # tóc dài ngang vai
    # Khuyên tai vàng (chấm nhỏ)
    ctx.set_source_rgb(0.78, 0.60, 0.20)
    ctx.arc(-18, 5, 2, 0, 2*math.pi); ctx.fill()
    ctx.restore()
```

## Công thức scene chuẩn (8 scene đã duyệt)

1. Mỗi scene: `gradient_bg(ctx, c1, c2)` 2 màu (navy/gold, xanh lá, đỏ tối...) + MC + yếu tố minh họa + text
2. MC đặt: giữa (scene hook/kết, scale 1.3-1.5) hoặc lệch trái/phải (scene có biểu đồ, scale 0.9-1.2)
3. Text: vàng gold `#C89933` cho tiêu đề (font bold 24-32), trắng cho phụ (16-20), góc trên trái
4. Yếu tố scene (vẽ bằng Cairo primitive):
   - Chi phí cơ hội → cọc đồng xu vàng `$`
   - Lãi kép → đường growth chart xanh `(0, 0.85, 0.45)` + chấm vàng cuối
   - Dòng tiền vs tài sản → ngôi nhà viền vàng + mũi tên xanh/đỏ
   - Đòn bẩy → tam giác vàng (điểm tựa) + thanh ngang

## Pitfalls

- Font tiếng Việt trên VPS: `DejaVu Sans` — luôn gọi `ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)`.
- Output PNG 640x360 rồi ffmpeg ghép concat → 1280x720 upscale mất nét nhẹ nhưng chấp nhận được cho test; render thẳng 1280x720 nếu cần nét.
- Ghép scene + audio: viết `concat.txt` (file + duration) → `ffmpeg -f concat` → mux audio `-shortest`. Duration mỗi scene = tỷ lệ chars/audio duration, min 8s.
- Dùng `python3.11` (PIL/cairo cài cho 3.11, không phải python3 mặc định).
