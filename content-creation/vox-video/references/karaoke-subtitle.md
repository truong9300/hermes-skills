# Karaoke Subtitle — Word-Level Highlight

## Principle
Each scene's subtitle text is split into words. Each word gets an equal time slice of the scene duration. The current word is drawn in highlight orange; past words are dimmed; future words stay normal black.

## When invoked
User says "karaoke", "phụ đề karaoke", or "chữ chạy theo giọng". Also applied by default to all new VOX videos per user preference (Quan Vũ @tigervu).

## Code (Cairo render loop replacement)

```python
# === KARAOKE SUBTITLE BLOCK (replace plain subtitle block) ===
kwords = txt.split()
if len(kwords) > 0:
    wdur = (se - ss) / len(kwords)
    wi = int((sec - ss) / wdur) if wdur > 0 else 0
    if wi >= len(kwords): wi = len(kwords) - 1
    if wi < 0: wi = 0

    # Auto-wrap into lines (max 28 chars)
    lines = []; cur = []
    for w in kwords:
        test = ' '.join(cur + [w])
        if len(test) > 28 and cur:
            lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    if len(lines) > 3: lines = lines[:3]; lines[-1][-1] = lines[-1][-1][:-3] + '...'

    # Find which line has current word
    word_idx = 0; cur_line = 0
    for li, line_words in enumerate(lines):
        if word_idx + len(line_words) > wi:
            cur_line = li; break
        word_idx += len(line_words)
    line_word_start = sum(len(l) for l in lines[:cur_line])
    local_wi = wi - line_word_start

    by = int(H * 0.63); bh = len(lines) * 38 + 38
    ctx.save(); rr(ctx, 8, by, W-16, bh, bi*10+1); ctx.set_source_rgba(1,1,1,0.8); ctx.fill(); ctx.restore()

    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(26)
    slide = int((1-sp)*20) if sp < 0.3 else 0

    for li, line_words in enumerate(lines):
        ypos = by + 22 + li * 38 + 14 + slide
        total_w = sum(ctx.text_extents(w)[4] + 8 for w in line_words) - 8
        cx = W/2 - total_w/2
        for wi2, w in enumerate(line_words):
            xb, yb, lw, lh, xa, ya = ctx.text_extents(w)
            is_cur = (li == cur_line and wi2 == local_wi)
            if is_cur:
                ctx.set_source_rgba(0.88, 0.55, 0.10, alpha)  # orange
            else:
                ctx.set_source_rgba(0.16, 0.14, 0.12, alpha)
            ctx.move_to(cx, ypos); ctx.show_text(w)
            cx += lw + 8
```

## Integration Note
The `fade=min(1,(sec-ss)*3); alpha=fade*0.9` line must remain above this block — it controls the overall fade-in of the subtitle strip. The karaoke block only replaces the `for li,l in enumerate(lines): ctx.show_text(l)` section.
