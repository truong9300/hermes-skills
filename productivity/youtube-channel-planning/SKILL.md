---
name: youtube-channel-planning
description: End-to-end YouTube channel planning for AI-produced faceless documentary channels — niche research, competition analysis, script writing, thumbnail production, cost estimation, and publishing strategy. Supports multi-market parallel research via delegation.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  domain: [content-creation, youtube, video-production, kids-content, asian-markets]
  trigger_phrases: ["youtube kênh", "chọn ngách youtube", "làm kênh youtube", "youtube channel", "niche research", "mở kênh", "content creation", "ai video channel", "faceless channel", "sticker book", "dress up sticker", "paper doll", "ASMR sticker", "trẻ em", "kids channel", "kênh thiếu nhi", "sticker dress up"]
  related_tools: [delegate_task, web_search, web_extract, image_generate, terminal, video_generate, text_to_speech]
---

# YouTube Channel Planning (AI Documentary)

A systematic workflow for researching, planning, and launching YouTube channels that produce **faceless documentary-style content using AI** — primarily Seedance 2.0 (or equivalent video gen) + TTS voiceover.

## When to use this skill

The user asks you to help plan a YouTube channel, research niches, write scripts, estimate production costs, or build a publishing strategy. Especially when they mention:
- "mở kênh youtube" (starting a YouTube channel)
- "tìm ngách" (finding a niche)
- "làm video bằng AI" (making videos with AI)
- Multiple target markets/countries
- "kênh ngách" (niche channel)

## Workflow

### Phase 1: Niche Research (Parallel)

When the user wants to explore multiple markets simultaneously:

1. **Dispatch parallel research sub-agents** via `delegate_task` with batch mode — one subagent per target market/country.

2. **Each subagent goal template:**
   ```
   Nghiên cứu thị trường YouTube ngách tại [COUNTRY/MARKET] năm 2026.
   Tìm chủ đề có:
   - Nhu cầu xem cao (search volume)
   - Cạnh tranh thấp (ít đối thủ chất lượng)
   - Phù hợp sản xuất bằng AI (documentary/educational/faceless)
   - CPM cao (advertiser demand)
   - Evergreen (giá trị lâu dài)
   
   Format trả về: bảng 5-7 ngách, mỗi ngách có:
   - Tên ngách, CPM ($), mức cạnh tranh (Thấp/TB/Cao)
   - Điểm phù hợp AI (1-5)
   - Gợi ý 5-6 video ý tưởng cụ thể
   - Đối thủ chính (kênh YouTube + subscriber count)
   - Nhận xét chiến lược
   ```

3. **Collect results** — each subagent returns independently; present a unified comparison table.

4. **Validate local trends** — check local news sources (NHK, Mainichi, Kompas, etc.) to distinguish passing fads from structural market opportunities. A niche backed by real-world supply shortages and cultural adoption (like Japan's 2026 3D bubble sticker craze) is far more durable than a TikTok-driven micro-trend.

5. **Account for the "Made for Kids" RPM penalty** — kids content pays 50-70% less than general content because COPPA restricts personalized ads. Multiply the market CPM by 0.2-0.4 to get a realistic kids RPM estimate. Example: Japan's $11.58 CPM → ~$2-5 RPM for kids content; India's $0.77 CPM → ~$0.10-0.25 RPM.

6. **Let the user pick** one market/niche. If they say "Em làm hết khả năng, hoàn toàn quyết định" (full autonomy), pick the strongest opportunity yourself, justify it with data, and proceed to Phase 2.

### Phase 2: Tool Configuration & Cost Estimation

Before creating content, ensure the production stack is ready:

1. **Verify video_gen is configured:**
   ```bash
   hermes portal info
   # Check: "Video generation via Nous Portal" (or similar)
   ```
   If not configured:
   ```bash
   hermes config set video_gen.use_gateway true
   ```

2. **Verify TTS is active** — OpenAI TTS via Nous Portal is free and included.

3. **Verify image_gen** for thumbnails — should already be active.

4. **Calculate per-video cost** using current Nous Portal FAL pricing:
   - Seedance 2.0: $0.0147/clip (~15s each)
   - PixVerse V6: $0.0053/clip (~10s each) 
   - LTX 2.3 22B: $0.0017/clip (~20s each)
   - TTS: free (via Nous Portal)
   - Image gen: $0.006/image (Flux 2 Klein)
   
   Formula: `(video_duration_seconds / clip_duration) × clip_cost + thumbnail_cost`

### Phase 3: Script Writing (10-min Documentary Format)

Write a full production script with this structure:

| Time | Section | Duration | Content |
|:----:|:--------|:--------:|---------|
| 00:00 | **Hook** | 30s | Grab attention with a provocative stat or question |
| 00:30 | **Context/History** | 1-2min | Background, origin, why it matters |
| 02:00 | **Core Content 1** | 1-2min | Main explanation with numbers, visuals |
| 03:30 | **Core Content 2** | 1-2min | Comparison, frameworks, or types |
| 05:30 | **Advanced Topic** | 1-2min | Deeper dive, pro tips, hacks |
| 07:00 | **Actionable Advice** | 1-2min | What the viewer should do |
| 08:00 | **Common Mistakes / Gotchas** | 1min | Pitfalls to avoid |
| 09:00 | **Summary** | 30s-1min | Recap key points |
| 09:45 | **Outro + CTA** | 15s | Subscribe, next video preview |

**Script format:**
```
## TIMESTAMP – Section Title

**[VISUAL: Description of what's on screen — animation, chart, scene]**

**VO:** Narration text. Natural, conversational tone. Use local terminology for the target market.

**[TRANSITION: Next visual description]**
```

### Phase 4: Thumbnail Generation

Use `image_generate` with Flux 2 Klein (default image gen model) to create YouTube thumbnails.

**Prompt template for finance/business documentaries:**
```
YouTube thumbnail for [TOPIC]. Bold text overlay area on top/bottom.
Background: [relevant visual — skyline, graphs, money, location].
[Key visual element — person pointing, giant numbers, dramatic contrast].
Professional, clean, [COLOR SCHEME] color scheme.
Dark gradient at [top/bottom] for text overlay.
Photorealistic, 4K, high contrast, clickbaity YouTube style
```

Save to `assets/thumbnail-video-NN.png` alongside the script.

### Phase 5: Publishing Plan

Create a structured publishing plan as a markdown file with:

1. **Series structure** — 10 videos minimum, each with specific SEO keyword target
2. **Posting schedule** — 2 videos/week (Tuesday + Thursday recommended for AU/US)
3. **Per-video metadata**:
   - Title (keyword-optimized)
   - SEO primary + secondary keywords
   - Expected search volume
4. **Monetisation roadmap** — phased (AdSense → Affiliate → Sponsorship)
5. **Budget tracking** — actual costs per video

## Pitfalls

- **"Made for Kids" RPM is 50-70% lower than general CPM.** COPPA disables personalized ads on kids content. Always use a 0.2-0.4× multiplier when projecting revenue: e.g. India's $0.77 CPM yields ~$0.10-0.25 RPM. 1M views on a kids channel in India = ~$100-250, not $770.
- **AI video models generate short clips (5-20s max)**, not continuous long videos. Multiple clips must be stitched in editing (CapCut/Premiere).
- **Consistency across clips** — each generation produces different visuals; plan editing transitions accordingly.
- **YouTube AI Policy 2026** requires original insight/storytelling, not copy-paste Wikipedia-style content. Script must have a narrative arc.
- **Local language TTS matters** — for Japanese market, users hate robotic voices. Use OpenAI TTS quality voices.
- **CPM varies wildly by niche** — finance/insurance niches in AU can be $28-48 CPM vs wildlife at $8-15. Factor this into niche selection.
- **Keyword strategy** — finance niches on YouTube get ~75% of views from YouTube Search, not browse/recommended. Titles must be search-optimised.
- **Native-language search matters.** When researching non-English markets, search in the local language (e.g. シール帳 for Japan, 스티커북 for Korea, bukustiker for Indonesia) to find local channels that don't appear in English results. English-only searches miss 80%+ of local competitors in Asian markets.
- **Use multiple CPM sources.** YTface (ytface.com/cpm-rates-by-country) and Mediacube (mediacube.io/en-US/blog/youtube-cpm) both maintain current country-level CPM tables. Cross-reference them — they often disagree by 2-5× on Tier 3 markets.
- **Do NOT run `hermes tools` via pipe/subprocess** — it requires an interactive terminal TUI. Use `hermes config set` for non-interactive config changes.

## Verification

After creating scripts and assets, verify:
1. Script file exists in project directory
2. Thumbnail image exists (check file size > 50KB)
3. Publishing plan document exists with 10+ video ideas
4. Video gen is confirmed active (`hermes portal info`)
5. Budget is within user's available credits

## See Also

- `productivity/powerpoint` — if the user wants a slide deck version of the research
- `creative/sketch` — if the user wants visual mockups of channel branding
- The `delegate_task` tool for parallel niche research across markets

### Reference Files

| File | Content |
|------|---------|
| `references/sticker-book-niche-asia-research.md` | Sticker book / dress-up sticker YouTube niche across 5 Asian markets (Japan, Indonesia, Thailand, India, Korea). Includes CPM tables, top channels, sub-niche opportunities, and recommended market entry strategy. |
| `references/australia-niche-research-2026.md` | Australian personal finance, cost of living, and property niches |
| `references/usa-niche-research-2026.md` | US general documentary niches |
| `references/japan-niche-research-2026.md` | Japanese documentary niches (finance, culture, tech) |
| `references/video-model-quality-comparison.md` | PixVerse vs LTX vs Seedance quality/cost comparison |
