# Vietnamese Tech News — VOX Adaptation Guide

## Source
Base content from Vietnamese tech news sites (VNExpress, Thanh Nien, VietnamNet).
Extract via `web_extract(url)` — the article body sits below the navigation menu.

## Examples from this session

### Grok 4.5 (English, tech)
- Script: specs → impact → future tense
- Accent: cyan `(0, 200, 255)`
- Backgrounds: space, AI, rocket, servers, code
- Duration: 55s / 1628 frames
- Pexels queries: "space rocket launch", "artificial intelligence brain", "spacex starship", "neural network", "AI code programming"

### 6G Vietnam (Vietnamese, telecom)
- Script: news → tech specs → national pride → future
- Accent: blue `(0, 150, 255)`
- Backgrounds: telecom towers, fiber, servers, Vietnam tech
- Duration: 44s / 1315 frames
- Pexels queries: "5G tower technology", "Vietnam telecommunication", "fiber optic network", "mobile communication tower"

## Scene template for Vietnamese news
```python
scenes = [
    (0, 4,   "Lead sentence — what happened.", "HEADLINE", "📡", 0),
    (4, 8,   "Key detail — who, when, how.", "DETAIL", "🇻🇳", 1),
    (8, 12,  "Tech specs / numbers / comparisons.", "CONCRETE", "📊", 2),
    (12, 16, "Impact — why it matters.", "WHY IT MATTERS", "💡", 3),
    (16, 20, "Vietnamese angle / national context.", "VIET NAM", "🇻🇳", 4),
    (20, 24, "Future outlook — what's next.", "WHAT'S NEXT", "🚀", 5),
]
```
