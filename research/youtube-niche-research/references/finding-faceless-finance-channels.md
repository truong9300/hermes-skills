# Finding Faceless Personal Finance Channels by View-to-Subscriber Ratio

A targeted research methodology for discovering YouTube channels in the **Personal Finance / Money / Investing** niche that have **high views but low subscribers (<100K)** — the "undervalued channel" pattern. Personal finance has the highest CPM/RPM on YouTube ($15–$45 CPM), making these channels particularly lucrative.

## Why This Niche Is Different From AI/Tech

| Factor | Personal Finance | AI/Tech |
|--------|----------------|---------|
| CPM/RPM | $15–$45 CPM / $8–$17 RPM | $8–$15 CPM / $4–$8 RPM |
| YMYL Risk | **Very high** — YouTube applies strict scrutiny | Low-moderate |
| Common faceless formats | Whiteboard/stick figure, stock footage + voiceover, animated charts | Screen recording, tool demos, news roundups |
| Sub-100K channels | Harder to find named examples (creators stay anonymous) | Easier to find (channels promote handles) |
| Disclosure requirements | "Not financial advice" disclaimer mandatory | Not required |
| AI persona restrictions | AI voice CANNOT pose as financial expert = demonetization | Generally safe |

## Search Query Patterns

### Web search (works on any platform)
```text
# Direct channel discovery
"personal finance" OR "money" OR "investing" faceless YouTube channel "few subscribers" views

# Look for breakout stories
"How this faceless finance channel grew" "subscribers" "views"
faceless finance YouTube "viral" "under 10k" subscribers

# Analytics site lookups
outlierkit.com/channel/ subscriber count finance
socialblade.com youtube handle "finance" OR "invest" OR "money"

# CPM/RPM research
"finance" "RPM" "YouTube" "CPM" "per thousand views" 2026
"personal finance" YouTube faceless RPM $15

# Medium articles (often share case studies)
site:medium.com faceless finance channel "subscribers" "views"
site:medium.com "faceless" "finance" "YouTube" case study

# Reddit discussions
site:reddit.com "faceless" "finance" OR "money" channel "views" "subscribers"
site:reddit.com/r/PartneredYoutube finance faceless RPM
site:reddit.com/r/NewTubers finance channel high views
```

### YouTube scraper via curl (when browser is unavailable)
```bash
# Get subscriber count from channel about page
curl -s "https://www.youtube.com/@CHANNEL_HANDLE/about" | grep -oP 'subscriberCountText.*?simpleText":"[^"]*"'

# Get video view count
curl -s "https://www.youtube.com/watch?v=VIDEO_ID" | grep -oP '"viewCount":"[^"]*"'

# Note: YouTube often blocks unauthenticated requests or returns localized content
```

## Multi-Source Analytics Stack

| Source | Best For | Notes |
|--------|----------|-------|
| **OutlierKit** (outlierkit.com/resources/youtube-finance-niche-creators/) | Full finance channel breakdowns: subscribers, avg views, total views, est. revenue | Has dedicated finance niche pages. Free tier shows data without login. |
| **SocialBlade** (socialblade.com/youtube/handle/...) | Daily subscriber/view graphs, growth over 30 days | Best for verifying growth trajectory. |
| **vidIQ** (vidiq.com) | Channel outlier detection, content gap analysis | Paid tier needed for Outliers tool (high views + low subs filter). |
| **faceless.my** | Curated faceless channel comparison tables | Good starting point, lists include subscriber counts and revenue estimates. |
| **Medium articles** | Case studies with specific channel examples | Authors often name channels and share view/sub data. Search for "analyzed 50 faceless channels" type articles. |
| **YouTube channel about pages** via curl | Direct subscriber count | Works inconsistently (YouTube may block). Use third-party sites as fallback. |

## Research Workflow

### Step 1 — Start with broad category searches

Launch simultaneous searches across multiple angles:

```bash
web_search(query="faceless finance YouTube channel low subscribers high views 2026")
web_search(query="personal finance faceless YouTube channel under 100k subscribers")
web_search(query="youtube finance investing faceless animated explainer channel examples")
```

### Step 2 — Mine named channels from article results

Articles and lists (not YouTube itself) are the best source for named channels under 100K:
- **OutlierKit** finance creator pages → filter for subscriber counts under 100K
- **Medium** articles analyzing faceless channels → often name specific channels
- **Reddit** posts asking for channel recommendations → check comments for handles
- **Nichehacks.com**, **Fliki.ai blog**, **flowshorts.app** — publish "best faceless niches" articles that sometimes name specific channels

### Step 3 — Verify faceless status and view counts

For each candidate channel:
1. Search for the handle + "subscribers views" to find analytics pages
2. Check video thumbnails via search — do they show a face or not?
3. Use SocialBlade or OutlierKit to verify sub count and view count
4. Note the **view-to-sub ratio** (total views ÷ subscribers)
5. Check if recent videos have high view counts or if it's all from one old viral hit

**Good ratio targets for personal finance:**
- 20:1 (views:subs) = decent — typical for growing finance faceless channels
- 100:1 = strong breakout potential
- 500:1+ = viral mismatch (rare, channel will grow fast if it sustains)

### Step 4 — Assess content format

For each verified faceless channel, note the **format** because it determines replicability:

| Format | Production Time | Skill Level | RPM Potential | Examples |
|--------|:--------------:|:-----------:|:-------------:|----------|
| **Whiteboard / stick figure animation** | 2-5 hrs | Medium | $15–$40 CPM | Primate Economics, whiteboard finance channels |
| **Stock footage + AI voiceover** | 1-3 hrs | Low | $18–$45 CPM | Ban The Financial Historian-style |
| **Animated charts + narration** | 3-6 hrs | Medium-High | $15–$35 CPM | Economics Explained-style (but scaled down) |
| **AI-generated 2D animation** | 4-8 hrs | Medium | $15–$30 CPM | AI Cash Tom-style stickman stories |

### Step 5 — Cross-reference CPM claims

Personal finance CPM data varies widely by source. Cross-reference at least 3:

| Source | Claimed Personal Finance CPM |
|--------|:---------------------------:|
| OutlierKit (2026) | $15–$30 |
| Nichehacks (May 2026) | $15–$40 |
| Fliki.ai (2026) | $15–$30 |
| faceless.my (2026) | $15–$40 |
| Tugan.ai (2026) | $15–$50 |

**Most realistic range for US audience:** $15–$35 CPM / $8–$17 RPM.

## Channels Found Via This Method

### Under 100K (fully faceless, personal finance / money)

| Channel | Est. Subs | Total Views | Format | View/Sub Ratio |
|---------|:---------:|:-----------:|--------|:--------------:|
| **Ban The Financial Historian** (@Banthefinancialhistorian2) | ~22.4K | ~1M+ (36 videos) | Financial history voiceover + stock footage | ~45:1 (some videos hit 732K views) |
| **AI Cash Tom** (@AICashTom0) | ~10.6K | ~1.5M+ (67 videos) | AI finance faceless tutorials | ~10:1 (best video: 112K views) |
| **Explained Vault** | ~1-5K (est.) | <100K (est.) | Finance explainers | Unknown — very new/small |

### Whiteboard/Stick Figure Finance (Anonymous Examples from Research)

| Source | Reported Stats | Format |
|--------|:-------------:|--------|
| Medium article "3 Best Faceless Niches 2026" | 20-30K subs, 800K+ views on individual videos (2 months old) | Whiteboard animation personal finance |
| Moe Lueker blog | "35 AI videos, $8K/month" and "100K subscribers from 29 videos" | Stick figure finance animation |
| AI Fire article "How I Built My Own VIRAL AI Inspirational Finance Channel" | Growing rapidly with AI tools | Stock footage + motivational finance voiceover |

### Slightly Over 100K (reference templates — were *recently* under 100K)

| Channel | Subs | Total Views | Format | Est. Revenue |
|---------|:----:|:-----------:|--------|:-----------:|
| **Nick Invests** (@nickinvestsUS) | ~187K | ~10M+ | Stock footage finance explainers | $5K–$15K/mo (est.) |
| **Primate Economics** (@Primateeconomics) | ~561K | ~30.1M | Monkey/banana economics animation | $3K–$10K/mo |
| **Financial Historian** (@Financial.Historian) | ~161K | ~8.6M | Finance documentary voiceover | $2K–$8K/mo (est.) |
| **Chill Financial Historian** | ~130K | ~5M+ | Finance podcast/commentary | $1K–$5K/mo (est.) |

## Key Insights

1. **Personal finance faceless channels under 100K are elusive** — the format works so well (high RPM + high demand) that successful ones blow past 100K quickly. Most under-100K examples are either very new (<3 months old) or inconsistent uploaders.

2. **Whiteboard/stick figure is the most underserved sub-niche** within personal finance faceless. Multiple article sources confirm 20-30K channels hitting 800K+ views within 2 months, but these channels generally don't promote their handles in articles.

3. **AI persona posing as a financial expert = **immediate** demonetization risk** (per YouTube's July 2026 policy update). Educational content explaining concepts neutrally + "Not financial advice" disclaimer is the safe approach.

4. **The "high views, low subs" pattern in finance is usually temporary** — the view/sub gap closes within 3-6 months of consistent uploading as YouTube's algorithm starts recommending the channel more broadly.

5. **Most analytics tools (vidIQ Outliers, ChannelSpy, 1of10) charge for the outlier-finding feature** — this is the core paid value proposition. Free workarounds exist (manual searches + cross-referencing) but are slower.

## Platform Limitations

- **Browser tool unavailable on some platforms** (Android ARM64) — cannot browse YouTube directly. All data must come from analytics sites and search results.
- **Small channels (<5K subs)** rarely appear in analytics site indexes.
- **YouTube channel pages block unauthenticated curl requests** — extract stats from third-party analytics instead.
- **"Faceless" is not a YouTube category** — must infer from content format and video thumbnails.
- **Subscriber counts from third-party sites are estimates** — typically within 5-10% of actual. Use SocialBlade for the best free estimates.

## References

- `us-niches-2026.md` in this skill — covers US niche rankings including Sovereign Finance
- `finding-faceless-ai-channels.md` in this skill — parallel methodology for AI/Tech niche
- `keyword-research-workflow.md` in this skill — keyword research for niche validation
