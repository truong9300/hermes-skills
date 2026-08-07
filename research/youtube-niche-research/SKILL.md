---
name: youtube-niche-research
title: YouTube Niche Feasibility Research
description: Systematic workflow for researching a YouTube content niche — competition analysis, CPM/RPM benchmarks, policy risk assessment, AI-generation feasibility, and sub-niche discovery. Use before building any channel to validate the opportunity exists and the risks are understood.
triggers:
  - Research a YouTube niche
  - Evaluate if [topic] is viable on YouTube
  - Can I make AI [type] videos
  - YouTube channel idea validation
  - Is [niche] saturated on YouTube
---

## When to use

Before building a channel, before buying tools/equipment, or when the user asks "is [topic] viable on YouTube?" This answers:

- Is there proven demand? (view counts on existing videos)
- Who are the competitors and how big are they?
- What's the likely ad revenue? (CPM/RPM by niche tier)
- What policy or copyright risks exist?
- Can AI help, and what's the risk of YouTube flagging it?
- What sub-niches are underserved?

## Workflow

### Phase 0 — Nghiên cứu kênh đối thủ TRƯỚC (ưu tiên hơn keyword research)

**Quy tắc vàng:** Copy FORMAT, không copy CONTENT. Tìm format thắng ở niche A → áp dụng cho niche B.

**Cách tìm reference channels:**
1. Search core keyword trên YouTube → filter "This year" → sort "Most viewed"
2. Ghi lại kênh có **tỉ lệ view/sub cao** (video 50K+ view nhưng chỉ 5K sub = cầu > cung)
3. Like/subscribe để YouTube gợi ý thêm kênh tương tự

**Opportunity scoring (khi search keyword):**
| Top result | Ý nghĩa |
|:----------:|---------|
| <50K views + kênh nhỏ | ✅ Cơ hội ngon — vào ngay |
| 50K-200K views | ⚠️ Cạnh tranh vừa |
| >200K views + kênh lớn | ❌ Cạnh tranh cao, cần góc nhìn khác |

**Format transfer example:**
| Format gốc (Niche A) | Áp dụng (Niche B) |
|---------------------|-------------------|
| "How AI is changing education" | "How AI is changing investing" |
| "Top 10 tools for developers" | "Top 10 ETFs for 2026" |
| "The truth about dieting" | "The truth about FIRE movement" |

**Prompt keyword research (dùng sau khi có reference channels):**
```
Tôi đang nghiên cứu ngách [TOPIC] cho YouTube Mỹ.
Dựa trên các kênh thành công: [channel1, channel2...]
1. TOP 20 head keywords
2. TOP 30 long-tail keywords có search volume
3. Câu hỏi phổ biến của người xem
4. Đề xuất video title cho mỗi keyword
Đánh giá: Competition level, Trending potential, Suitable format
```

### Phase 1 — Channel Discovery (parallel searches)

Launch **simultaneous** searches to find the full competitive landscape:

```
web_search(query="[niche] YouTube channel popular views [year]")
web_search(query="[niche] OR [related term] YouTube video millions views")
web_search(query="[specific channel name] YouTube subscribers views")
```

**Key sources for channel data:**
- YouTube channel 'about' pages — subscriber count, total views, channel description
- `youtubers.me` — estimated earnings, view growth over time, subscriber history
- `socialblade.com` — daily analytics, growth trends
- `socialcounts.org` — channel analytics, subscriber counts, view counts, weekly/daily breakdowns, revenue estimates, and engagement metrics (avg views per video, views per subscriber, subs per video). Useful as a fast, free alternative to SocialBlade for smaller channels.
- `vidiq.com/youtube-stats` — channel stats (may return 404 for smaller channels)
- Reddit (`r/NewTubers`, `r/PartneredYoutube`) — creator anecdotes about the niche
- `outlierkit.com` — full channel breakdowns including avg views, est. revenue, faceless classification
- `faceless.my` — specifically curated faceless AI/news channel comparison tables
- `videos.feedspot.com` — large curated lists of YouTube channels by niche with subscriber counts
- `noodletomato.com/niches/` — Niche analytics hub with breakout video detection, per-channel subscriber/view/earnings data, and sub-niche comparison tables. Covers 50+ niches including geography facts, country fun facts, US state facts, country data comparisons, and what-if scenarios.
- `echoetch.com/blog/best-faceless-youtube-niches` — Live YouTube API data by niche: median views/day, small-channel share % (videos from channels under 100K subs), median runtime, and a practical verdict. Updated periodically. Excellent for validating niche accessibility before deep-diving into specific channels.
- **YouTube InnerTube API** (via curl) — Direct API access without a browser. Use the public web client key with the InnerTube JSON API to search for channels and retrieve subscriber counts, video counts, and handles. Works when browsers are unavailable (Android ARM64, headless/SSH). See `references/finding-faceless-mmo-sidehustle-channels.md` for exact curl commands and JSON parsing.

**For finding channels by view-to-subscriber ratio** (e.g., "faceless AI channels under 100K subs with high views"), use the targeted multi-source workflow in `references/finding-faceless-ai-channels.md`.

**For the MMO / Side Hustle niche** (high CPM $15-20), see `references/finding-faceless-mmo-sidehustle-channels.md` — verified channels with up to 56:1 view-to-sub ratios, niche CPM benchmarks, and the InnerTube API curl technique for when browser tools are unavailable.

**NoodleTomato breakout video technique:** NoodleTomato's niche pages show a "breakout videos" section — videos that pulled in far more views than their channel had subscribers. This is the single strongest signal of underserved demand. The most-viewed video column also shows the sub count of the channel that produced it (e.g., "3.8M views from a 38K subscriber channel"). Filter for channels with view-to-sub ratios above 100:1 as greenfield opportunities.

### Phase 2 — View Count Triage

Categorize every competitor by typical views per video:

| Tier | Views | Meaning |
|------|-------|---------|
| Tier 1 (Giants) | 10M+ | Saturated at top, but format is validated |
| Tier 2 (Growth) | 100K–5M | Sweet spot — demand exists, competition manageable |
| Tier 3 (Small) | 1K–100K | Greenfield opportunity if growth trajectory is good |
| Tier 4 (Dead) | <1K | Format may not work for this niche |

**Key metric:** look for **channels with few videos but high views** — these signal underserved demand (e.g., Sticker Full Time: 5 videos, 13.6M views).

### Phase 3 — CPM / Revenue Analysis

Use the **niche tier framework** from current CPM research:

| Tier | Typical RPM | Example Niches |
|------|-------------|----------------|
| High-CPM | $8–$16 | Personal Finance, Business, Tech/SaaS |
| Mid-CPM | $3–$7 | Education, Travel, Health, News |
| Low-CPM | $2–$4 | Lifestyle, Gaming, Comedy |
| Floor | $0.50–$2 | **Made-for-Kids**, Music |

**Source:** MyCoCreator.ai publishes annual CPM-by-niche benchmarks (search for "youtube cpm by niche [year]"). Also check Gyre.pro's monetization guides.

**Revenue math:** RPM × (views ÷ 1000) = AdSense revenue before taxes.
- But: ~50% ad fill rate further cuts effective revenue
- Shorts RPM: $0.01–$0.07 (20–100× less than long-form)

**Real revenue strategy:** For low-CPM niches (kids, music), AdSense alone is insufficient unless doing hundreds of millions of views/month. Factor in brand deals ($3–$8 CPM for integrations) and content licensing.

### Phase 4 — Risk Assessment

Evaluate these dimensions for every niche:

1. **YouTube policy risk** — Does the content trigger "Made for Kids" designation? (loses comments, community features, personalized ads)
2. **"Inauthentic Content" policy** (renamed from "Repetitious Content" July 2025) — targets mass-produced AI content, AI-narrated slideshows, templated compilations. Pure AI automation is high-risk. Human-edited hybrid is lower-risk.
   - **July 2026 clarification:** 3 new categories: Generic/Repetitive, Unsatisfying/Off-Putting, and **AI Persona as Human Expert** (synthetic presenter giả làm chuyên gia finance/health/legal/politics = demonetization)
3. **YMYL risk (Finance/Health/Legal/Politics)** — YouTube áp dụng tiêu chuẩn cao nhất cho "Your Money or Your Life" content:
   - 🔴 AI persona đưa ra lời khuyên cụ thể ("hãy mua", "tôi khuyên") = demonetization
   - 🔴 AI voice tự xưng chuyên gia = channel-wide demonetization
   - 🟢 Giải thích kiến thức trung tính + disclaimer = an toàn
   - Luôn thêm "This is not financial/medical/legal advice" disclaimer
4. **Copyright risk** — If the niche relies on Disney, Nintendo, Marvel, or other IP, the channel has a shelf life. Documented in the Quora thread about Come Play With Me operating in Disney's gray zone.
5. **Channel-level enforcement** — One strike can kill years of work. Hedge with multiple channels.
6. **14-Rule Compliance Checklist (2026)** — Cần >= 11/14 để an toàn:
   | # | Rule | Ghi chú |
   |---|------|---------|
   | ✅ | Có persona/narrator cố định | Giọng đọc có tên, có cá tính |
   | ✅ | Format variation giữa các video | Không cùng template cho mọi video |
   | ✅ | Transformative commentary | Phân tích, bình luận, không chỉ đọc lại |
   | ✅ | Script có editorial decision | Không publish output model raw |
   | ✅ | Original b-roll | Không chỉ stock footage |
   | ✅ | Mixed footage sources | Đa dạng nguồn hình ảnh |
   | ✅ | AI disclosure trong YouTube Studio | Altered or Synthetic label |
   | ✅ | Named persona rõ ràng | "Xin chào, tôi là ..." |
   | ✅ | Cadence phù hợp | Không spam 3+ video/ngày |
   | ✅ | Script varied structure | Không skeleton giống nhau |
   | ✅ | Human review trước khi publish | Không auto-generate |
   | ✅ | No template-replicable | Mỗi video có format riêng |
   | ✅ | Value-add cho người xem | Insight, analysis, không chỉ facts |
   | ✅ | Disclosure đúng chỗ | Trong video description + settings |

### Phase 5 — AI Feasibility

For niches where AI generation is proposed, score each dimension:

| Factor | Green (safe) | Yellow (caution) | Red (risky) |
|--------|-------------|-------------------|-------------|
| Visual quality | AI can match or exceed current quality | AI is noticeably worse | AI looks obviously fake/generic |
| Sound | No voiceover needed (ASMR style) | AI voiceover acceptable | Human voice required for authenticity |
| Copyright | Original AI-generated characters | Generic public-domain themes | Requires Disney/Marvel IP |
| Policy risk | Human-edited hybrid workflow | Mostly automated | 100% templated AI pipeline |
| Competition | Few English competitors | Many non-English competitors | Many English competitors |

### Phase 6 — Write the Research Report

Structure the output as a markdown document with sections:
1. Executive Summary
2. Top Channels & Metrics (table format)
3. View Count Analysis
4. CPM / Revenue Analysis
5. Competition Level (by market/language)
6. Sub-Niches Identified
7. AI Feasibility Assessment (pros/cons table)
8. Recommended Strategy
9. Conclusion with verdict

Save to `~/.hermes/[niche]_research.md` for future reference.

### Views-to-Subscriber Ratio Signal

When assessing niche opportunity, the **views-to-subscriber ratio** (total views ÷ total subscribers) is a powerful signal:

| Ratio | Signal | Meaning |
|:-----:|--------|---------|
| < 10:1 | Low engagement | Channel may have bought subs or content underperforms |
| 10:1 – 50:1 | Normal | Healthy channel with typical engagement |
| 50:1 – 100:1 | Elevated | Strong demand — viewers watch but don't subscribe (common in education/science) |
| **100:1+** | **Greenfield opportunity** | Massive latent demand — viewers consume content without subscribing |

**Why some niches show inflated ratios:**

- **"Science/Space for Sleep" content** — 1-3 hour documentaries watched as background/sleep audio. Viewers get hours of watch time via autoplay but rarely click subscribe. Observed ratios of 100-164:1 in this sub-niche.
- **ASMR / Ambient / Music** — similar passive consumption pattern.
- **Stock-footage explainers** — one-off informational queries with no follow-on need.
- **Tutorial/search content** — a single video answers a specific question; viewer has no reason to subscribe.

**Action:** When you find channels with >50:1 ratios, there is likely underserved demand. Cross-reference with the niche's small-channel share % (EchoEtch data) to confirm the format works for small channels.

## Pitfalls

- **YouTube blocks channel pages for unauthenticated users** (403 errors). Extract what you can; analytics sites (youtubers.me) are more reliable for stats.
- **"Growth chasm" pattern in certain niches** — In niches like business documentaries, company breakdowns, and finance explainers, channels either stagnate under 10K subs or rapidly snowball past 100K. The 10K-100K band is often sparse. Don't assume a thin middle band means no demand — it may mean the format is winner-take-all within the algorithm. Cross-reference with EchoEtch's small-channel share % to confirm.
- **Web search alone cannot reliably surface small YouTube channel subscriber/view data.** Search engines don't index YouTube channel metadata for under-100K channels well. Always use analytics platforms (OutlierKit, SocialBlade, vidIQ) as primary data sources, and treat web-search results as clues to chase, not final data.
- **CPM data ages fast.** Use the most recent year's data. Benchmarks from 2024 are stale by mid-2026.
- **"Made for Kids" is a legal designation, not a choice.** YouTube's AI classifier may flag content even if you don't self-designate. The FTC COPPA penalties are real ($53K+ per violation).
- **The "Inauthentic Content" policy is actively enforced.** An 83K-sub AI-narrated true-crime channel was fully removed. Channels in this space should expect scrutiny.
- **Sticker Full Time (a real channel) was flagged by YouTube and had to migrate.** This format, while high-demand, attracts policy attention.
- **Don't confuse verification and monetization.** A channel can have millions of views but be demonetized if marked "Made for Kids."
- **Brand deals are the real revenue for kids content.** Don't build a kids channel on AdSense math alone.
- **Audience geography drastically affects CPM.** A US viewer is worth 30–50× an Indian viewer. Optimize content for Tier 1 countries.

## References

See `references/sticker-book-niche-research.md` for a complete worked example of this workflow applied to the sticker book unboxing / dress-up sticker YouTube niche.

See `references/keyword-research-workflow.md` for the detailed 7-step keyword research workflow (Thanh Hải method) — format-transfer strategy, prompt templates, keyword clustering, and SRT-to-image-prompt pipeline.

See `references/finding-faceless-finance-channels.md` for a targeted methodology to discover faceless personal finance channels with high views but low subscribers (<100K) — including niche-specific search patterns, CPM benchmarks, verified channel examples, and platform limitation workarounds.

See `references/finding-faceless-ai-channels.md` for a targeted workflow to discover faceless AI/Tech YouTube channels by view-to-subscriber ratio, including multi-source analytics cross-referencing, search query patterns, and the "skewed market" insight that AI faceless channels either pass 100K fast or stay small.

See `references/finding-faceless-robotics-channels.md` for a targeted workflow to discover faceless US YouTube channels in the Home Robotics / Gadgets review niche — search query patterns, multi-source analytics verification, content pattern analysis, and verified channel examples with view-to-sub ratios.

See `references/geography-country-facts-niche-2026.md` for a complete worked example of researching the Geography / Country Facts YouTube niche using NoodleTomato analytics — including sub-niche breakdowns, verified channel examples with view-to-sub ratios, breakout video analysis, and the specific methodology to extract channels by view-to-subscriber ratio from NoodleTomato's niche pages.

See `references/science-space-physics-niche-2026.md` for a complete worked example researching US YouTube channels in the Science/Space/Physics explainer niche — including verified channels under 100K subs with high views, views-to-subscriber ratio analysis, the "passive consumption" insight for sleep/background content, EchoEtch niche-level data, and underserved sub-niches identified.

See `references/finding-faceless-business-documentary-channels.md` for a targeted workflow to discover faceless US YouTube channels in the Business/Entrepreneurship documentary niche (company breakdowns, rise-and-fall stories) — including the key "growth chasm" insight (channels either stay under 10K or rapidly pass 100K), near-miss channels just above 100K, format reference channels to study, search query patterns, CPM benchmarks, and verified medium-to-large channel examples.

See `references/finding-faceless-real-estate-channels.md` for a targeted workflow to discover US YouTube channels in the Real Estate Investing niche — including the Thunderbit 179-channel YouTube API data report (the best available data source for this niche), verified channels with view-to-sub ratios, content format performance analysis (home tours at 3,010 median views vs listing/sale at 531), optimal video lengths per category, CPM benchmarks ($10-16 CPM), and the full top-15 ranking table with subscriber counts and 16-month view totals.

See `references/finding-faceless-self-improvement-channels.md` for a complete worked example researching US YouTube channels in the Self-Improvement / Productivity / Stoicism niche — including verified channels under 100K subs with high view-to-sub ratios (Stoic Mindset Lab US at 33:1), search query patterns, multi-source analytics verification, content format analysis (titles, length, visuals), underserved sub-niches, revenue benchmarks, and pitfalls specific to the stoic/philosophy space.
