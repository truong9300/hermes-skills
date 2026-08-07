# Reacting to Comments Format (2026)

An toàn nhất về copyright — 100% original commentary, không copy video ai.

## Khi nào dùng
- User muốn content finance/education nhưng an toàn policy
- User muốn tận dụng trending topics mà không copy video gốc
- Format hút engagement cao (người xem thích nghe comment được đọc)

## Scene Structure
```python
comments = [
    (start_sec, end_sec, "Comment text\nhere", "My reaction\nhere", "🚨"),
    ...
]
# Mỗi scene: (start, end, comment_lines, reaction_lines, emoji)
```

## Visual Layout
- **Comment box:** góc trên trái, nền xanh đậm viền vàng, icon 💬 + "Viewer Comment"
- **Reaction text:** dưới comment box, icon emoji + MY TAKE label + phản hồi bằng chữ to màu xanh lá
- **MC Host:** góc dưới phải
- **Progress bar:** dưới đáy
- **Top bar:** "REACTING TO [TOPIC] COMMENTS"

## Tại sao an toàn
1. Không copy video/song/image của ai
2. Commentary gốc hoàn toàn
3. Chỉ trích dẫn ý tưởng ngắn (fair use)
4. Viewers thích nghe comment được đọc + phản hồi

## Script viết mẫu (finance)
```python
comments = [
    (0, 22, "I only invest in crypto.\nStocks are for boomers.", 
            "Crypto-only is gambling.\nDiversification wins long term.", "🚨"),
    (22, 44, "I keep all my money in cash.\nThe market is too risky.",
            "Inflation eats cash.\nTime in market > timing market.", "💸"),
    (44, 66, "You need a lot of money\nto start investing.",
            "Start with $5 via fractional shares.\nHabit > amount.", "💡"),
    ...
]
```

## Code render pattern
```python
for fn in range(TOTAL):
    sec = fn / FPS
    ss, se, comment, reaction, emoji = current_comment
    
    # Comment box (top-left)
    ctx.set_source_rgba(0.15, 0.20, 0.35, alpha)
    ctx.rectangle(60, 90, 800, 130); ctx.fill()
    ctx.set_source_rgba(*GOLD, 0.3); ctx.set_line_width(1.5)
    ctx.rectangle(60, 90, 800, 130); ctx.stroke()
    
    # Comment text
    ctx.move_to(80, 150); ctx.show_text("💬 Viewer Comment")
    lines = comment.split('\n')
    for li, l in enumerate(lines):
        ctx.move_to(80, 180 + li*35); ctx.show_text(l)
    
    # Reaction (appears after delay)
    if sp > 0.15:
        ctx.move_to(80, 350); ctx.show_text(emoji)  # 40px font
        ctx.move_to(130, 340); ctx.show_text("MY TAKE")  # gold label
        ctx.move_to(80, 380); ctx.show_text(reaction)  # green, 28px bold
```

## Chi phí
| Khoản | Phí |
|-------|:---:|
| edge-tts | $0 |
| Cairo render | $0 |
| ffmpeg | $0 |
| Upload | $0 |
| **Tổng** | **$0** |
