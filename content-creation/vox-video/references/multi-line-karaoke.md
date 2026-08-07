# Multi-Line Karaoke (Poem / Couplet Style)

For videos where each scene contains 2+ lines of text (poetry, song lyrics, couplets). Both lines visible simultaneously, word highlighting tracking across lines.

## Scene Format (pre-split couplets)
```python
couplets = [
    (0, 5, "Lịch sử nước Việt ngàn đời,\\nBác Hồ viết gọn sáng ngời non sông.", "TITLE"),
]
```

## Render Loop Pattern
```python
lines = couplet.split('\\n')  # 2 lines
all_words = [w for line in lines for w in line.split()]
wdur = max((se-ss)/max(len(all_words), 1), 0.01)
wi = max(0, min(int((sec-ss)/wdur), len(all_words)-1))

# Find which line the current word belongs to
word_idx = 0; cur_line = 0
for li, line in enumerate(lines):
    lw_count = len(line.split())
    if word_idx + lw_count > wi:
        cur_line = li; break
    word_idx += lw_count
local_wi = wi - sum(len(l.split()) for l in lines[:cur_line]) if cur_line > 0 else wi

# Render each line
for li, line in enumerate(lines):
    words = line.split()
    ypos = by + li * 42
    total_w = sum(ctx.text_extents(w)[4] + 8 for w in words) - 8
    cx = W2 - total_w/2
    for wi2, w in enumerate(words):
        is_cur = (li == cur_line and wi2 == local_wi)
        ctx.set_source_rgba(1, 0.7, 0.1, alpha) if is_cur else ctx.set_source_rgba(1, 1, 1, alpha)
        ctx.move_to(cx, ypos); ctx.show_text(w)
        cx += ctx.text_extents(w)[4] + 8
```

## When to Use
- User sends poem or lyrical text
- Each scene = 2 lines (1 couplet)
- Position text higher on screen to fit both lines
- Slower pace (~2.5s per line pair) vs standard sentence timing (~4s)
- Add 2-3s silence at end for emotional landing
