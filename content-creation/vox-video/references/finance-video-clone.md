# Finance Video Clone — VOX Style

## Original Videos Cloned

| Video | Channel | Topic | Our length |
|-------|---------|-------|-----------|
| "Cần bao nhiêu vốn để có 5 triệu/tháng?" | Anh Nhân Viên Tài Chính | Tam giác dòng tiền: vốn - công sức - rủi ro | 52s / 1572 frames |
| "8 khoản đầu tư dưới 1 triệu/tháng" | Anh Ba Tài Chính | Vàng nhẫn, AI trả phí, quỹ mở, sách, bảo hiểm, thương hiệu, ngoại giao, sức khỏe | 55s / 1643 frames |
| Thu nhập thụ động - lời khuyên mõm | Anh Ba Tài Chính | Câu chuyện Nam kỹ sư IT mất 200tr, toán học 2.4 tỷ cần cho 10tr/tháng | 62s / 1874 frames |
| Lỗ hổng 45 ngày thẻ tín dụng | Anh Ba Tài Chính | Bẫy tâm lý quẹt thẻ, thanh toán tối thiểu, lật kèo ngân hàng | 64s / 1925 frames |
| 10 Nghề Tay Trái 2026 | Chú Béo Tài Chính | AI video editor, MXH, podcast, digital product, affiliate, khóa học, content reviewer, blog, nhập liệu, CTV | 58s / 1743 frames |
| Tương lai điện thoại 5 năm tới | Original script | Màn gập, AI, 6G, pin rắn, chip AI offline, sạc từ xa | 49s / 1470 frames |

## Render Performance Reference (Samsung A245F, Termux)
| Frames | Render Time | Stitch Time | Notes |
|--------|-------------|-------------|-------|
| 1102 | ~106s | ~30s | Fastest |
| 1470 | ~155s | ~35s | Typical |
| 1643 | ~178s | ~40s | Typical |
| 1743 | ~195s | ~45s | Slower |
| 1874 | ~260s | ~45s | Near boundary |
| 1925 | ~280s (4.6 min) | ~50s | Risky near 600s timeout |

## TTS Duration Reference (same ~130-word script)
| Voice | Duration | Call method |
|-------|----------|-------------|
| Default auto-detect | ~54s | text_to_speech tool |
| Nam Minh | ~46-62s | edge_tts.Communicate(text, vi-VN-NamMinhNeural) |
| Hoai My | ~49s | Same API |

Nam Minh speaks faster for short sentences but longer sentences with questions can stretch to 62s. Always ffprobe to get exact duration before setting TOTAL_FRAMES.

## Clone recipe

### 1. Transcript → condensed script
- Extract transcript via `web_extract`
- Target ~55-62s (52-62s with Nam Minh voice)
- Key message: identify the CORE insight (usually the ending paragraph)
- Write ~130-150 Vietnamese words
- 12 scenes, 4-6 seconds each

### 2. Scene breakdown pattern
```
Scene 1: Hook / question
Scenes 2-10: Each key point with number circle
Scene 11: Climax / key message
Scene 12: Call to action / conclusion
```

### 3. Color palette
- Finance: green (0.20, 0.55, 0.30) — money/investment
- Warning: red (0.78, 0.31, 0.20) — risk/danger
- Knowledge: navy (0.24, 0.31, 0.47) — education
- Gold: (0.82, 0.65, 0.16) — wealth/gold
- Growth: teal (0.31, 0.55, 0.24) — growth

### 4. Pexels queries
Finance topics share these queries:
"savings money", "rental property", "small business", "freelance work",
"investment portfolio", "passive income", "money growth", "financial freedom",
"real estate investment", "stock market", "cash flow", "budget planning",
"gold ring investment", "AI technology", "books learning",
"health insurance", "domain hosting website", "coffee meeting mentor",
"healthy food exercise"

### 5. Production pipeline
1. Write Vietnamese script (130-150 words)
2. TTS: `edge_tts.Communicate(text, 'vi-VN-NamMinhNeural')` → ~52-62s
3. Reuse existing `finance_oval/` cutouts (no new downloads needed for finance)
4. Reuse existing `paper_bg/` textures and `bg-music.mp3`
5. Render with Cairo: font Bangers, 540x960
6. Stitch: ffmpeg + bg-music.mp3 (15% volume)
7. Cost: $0

### 6. Script structure tips
- First 5s: hook question ("Cần bao nhiêu vốn?" or "Thu nhập thụ động, nghe hấp dẫn đúng không?")
- Use concrete numbers (1 tỷ 2, 200 triệu, 60%)
- End with actionable message
- Each scene = one sentence max (auto-wrap handles long text)
- Number circles guide viewer through 8-12 points

### 7. Naming convention
- Download script: `download-{topic}.py`
- Oval cutout script: `make-{topic}-oval.py` (or inline python -c)
- Render script: `render-{topic}.py`
- Output: `{topic}-video.mp4`
- Assets dir: `{topic}_bg/`, `{topic}_oval/`
