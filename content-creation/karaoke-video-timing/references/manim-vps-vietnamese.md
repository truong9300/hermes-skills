# Manim CE trên VPS — tiếng Việt & cài đặt (2026-07-31)

Ghi chú từ session làm video Manim "lãi kép" trên VPS LowendViet (Ubuntu 22.04, 2GB RAM, CPU-only). Skill bundled `manim-video` không sửa được → các pitfall này để đây.

## Cài đặt (VPS 2GB, disk hẹp)

```bash
# 1. manimpango build fail "fatal error: Python.h" → cần dev headers:
apt-get install -y python3.11-dev libpango1.0-dev

# 2. manim (0.20.1 OK):
pip3.11 install manimpango manim

# 3. Manim cần LaTeX NGAY CẢ khi chỉ dùng Text() (khởi tạo import):
apt-get install -y texlive-latex-base texlive-latex-recommended texlive-fonts-recommended dvisvgm
# ~280MB, cần thiết — thiếu thì lỗi FileNotFoundError: 'latex'
```

## Pitfall tiếng Việt (3 lỗi đã gặp)

1. **`axes.get_axis_labels(x_label="Năm", ...)` CHẾT:**
   `ValueError: latex error converting to dvi` / `Command \u invalid in math mode` — vì manim render label qua MathTex, dấu tiếng Việt không qua được LaTeX.
   **Fix:** tự tạo label bằng `Text()`:
   ```python
   xl = Text("Năm", font_size=24, color="#888888").next_to(axes.x_axis, DOWN)
   yl = Text("Số dư (tỷ)", font_size=24, color="#888888").next_to(axes.y_axis, LEFT)
   labels = VGroup(xl, yl)
   self.play(Create(axes), Write(labels), run_time=1.5)
   ```

2. **Scene class name có dấu ("LãiKép"):** manim hỏi "Choose number..." khi render theo tên → dùng `-a` render tất cả:
   ```bash
   python3.11 -m manim render -ql --media_dir /root/manim_media -a script.py
   ```

3. **Cache tex lỗi dính lại:** cùng hash file `.tex` lỗi → xoá cache trước khi render lại:
   ```bash
   rm -rf ~/.cache/manim media/Tex
   ```

## Render

```bash
python3.11 -m manim render -ql --media_dir /root/manim_media script.py Scene1 Scene2   # draft 480p
python3.11 -m manim render -qm --media_dir /root/manim_media -a script.py                # 720p
# Ghép scenes:
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy final.mp4
```

- `-ql` = 854x480/15fps, `-qm` = 1280x720/30fps, `-qh` = 1920x1080/60fps
- VPS 1 core: scene ngắn (10-15s) ~1-4 phút render ở -ql
- Disk: manim_media + texlive chiếm ~300MB — kiểm tra `df -h /` trước
- Với số liệu karaoke/đồ thị: ưu tiên Text() thay MathTex khi dùng tiếng Việt
