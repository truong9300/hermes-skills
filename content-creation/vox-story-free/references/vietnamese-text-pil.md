# Vietnamese Text Rendering with PIL

## Encoding — QUAN TRỌNG

**Không gõ Vietnamese text trực tiếp trong bash `-c "..."` command.** 
Nested quotes trong bash sẽ gây **mojibake** (dấu tiếng Việt bị hỏng).

✅ **Đúng:** Viết script `.py` local (Termux), scp lên VPS, chạy.
```python
# Trong file .py (UTF-8):
text = "Vi\u1ec7t Nam vs Th\u00e1i Lan"  # Unicode escape
```

✅ **Đúng:** Dùng file trên Termux, scp qua:
```bash
sshpass -p 'pass' scp script.py vps:/path/
ssh vps "python3.11 script.py"
```

❌ **Sai:** Gõ Vietnamese trong heredoc hoặc bash -c:
```bash
python3 -c 'print("Việt Nam")'  # Mojibake!
```

## Word Wrap cho màn hình 640x360

Font size 32-36 → max ~40 ký tự/dòng. Dùng bounding box để đo:

```python
def wrap_text(draw, text, font, max_width=580):
    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        bbox = draw.textbbox((0,0), test, font=font)
        if bbox[2] > max_width:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))
    return lines
```

## Center text vertically

```python
lines = wrap_text(draw, text, font)
y = (360 - len(lines) * 44) // 2  # center
for l in lines:
    bbox = draw.textbbox((0,0), l, font=font)
    x = (640 - (bbox[2]-bbox[0])) // 2
    draw.text((x, y), l, fill=(255,255,255), font=font)
    y += 44
```

## Shadow cho readability

```python
# Vẽ shadow trước (đen + offset), rồi text trắng lên trên
draw.text((x+2, y+2), l, fill=(0,0,0), font=font)     # shadow
draw.text((x, y), l, fill=(255,255,255), font=font)     # text
```

## Font availability

```bash
# Kiểm tra font hỗ trợ Vietnamese
fc-list | grep -i dejavu
# Kết quả: /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf

# Nếu thiếu:
apt-get install fonts-dejavu-core
```

DejaVu Sans hỗ trợ Vietnamese đầy đủ (Latin Extended). Arial cũng OK.

## Các lỗi thường gặp

| Lỗi | Nguyên nhân | Fix |
|:----|:------------|:----|
| Text hiện dấu ? hoặc ô vuông | Font không hỗ trợ Vietnamese | Dùng DejaVu Sans |
| Chữ tràn ra ngoài màn hình | Không word-wrap | Dùng `textbbox()` để đo |
| Text bị lệch không center | Không tính bbox height | `(360 - len(lines)*44)//2` |
| Dấu tiếng Việt bị hỏng | UTF-8 bị bash ăn mất | Viết file .py, ko dùng bash -c |
