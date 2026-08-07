# Finding Faceless Home Robotics / Gadgets Channels

## Methodology used July 2026

### Search Query Patterns

Triangulate multiple query shapes. These worked:

```
# Broad niche discovery
youtube faceless channel home robotics gadgets high views low subscribers under 100k
small youtube channel robot review gadget review high view count viral robotics 2025
"home robotics" OR "smart home gadgets" youtube channel 2025 growing fast under 100k

# Channel-specific discovery (when you spot a channel name in results)
"Eric's Tech World" youtube channel subscribers robot review
"The Tech Index" youtube channel subscribers views robot review

# View-to-sub ratio discovery
youtube "personal robot" review channel "under 10000" subscribers
"robot review" faceless youtube channel "high views" "low subscribers"
youtube "desktop robot" OR "AI robot" OR "companion robot" review small channel under 10000 subscribers
youtube robot review channel "under 5000" subs "100k" views faceless 2025 2026

# Analytics cross-reference
socialblade.com youtube handle [channelhandle]
sponsorradar.com channels [channelname]
```

### Multi-Source Analytics Workflow

YouTube blocks unauthenticated about pages (403 errors). Work around with:

1. **YouTube direct** (works ~50% of the time without login)
   - `web_extract(url="https://www.youtube.com/@Handle/about")` — may show subs/total views if lucky
   - `web_extract(url="https://www.youtube.com/@Handle/videos")` — shows video list with view counts

2. **SocialBlade** (most reliable for sub counts)
   - Format: `socialblade.com/youtube/handle/[handle]`
   - Shows: subscriber count, total views, video count, daily growth, estimated earnings
   - Works for most channels regardless of size

3. **SponsorRadar** (good for mid-sized channels)
   - Format: `sponsorradar.com/channels/[channelname]`
   - Shows: subscriber count, avg views, brand deals, estimated sponsorship rates
   - Best for channels with 10K+ subs

4. **ChannelsLike** (for finding similar channels)
   - Shows: related channels with subscriber counts, similarity percentage
   - Good for expanding the list once you have one anchor channel

5. **YouTube search results** (cross-reference)
   - Video descriptions often show the channel name next to view counts
   - Pattern: "Go to channel [Name] · [Name]·[X]K views" in extracted pages

### Key Metrics to Look For

| Signal | Meaning |
|--------|---------|
| View:Sub ratio > 5× | Underserved demand — content reaches beyond subscriber base |
| View:Sub ratio > 20× | Viral breakout — the format has proven mass appeal |
| < 5K subs with 100K+ views on a video | Greenfield opportunity — audience exists, channel is new |
| 50K+ subs with 200K+ views regularly | Established but not saturated — sweet spot for analysis |
| AI voiceover + compilation footage | Faceless automation pattern — easy to replicate |
| Product roundup format ("Top 10 Best X") | Low-effort, high-search-volume content angle |

### Channels Found — Home Robotics / Gadgets

| Channel | Subs | Peak Views | View:Sub | Country | Niche |
|---------|------|-----------|----------|---------|-------|
| Eric's Tech World | ~53K | 466K | 9× | US | Pure home robot reviews |
| Tech Call | 8.9K | 1.97M | 220× | US | Pet robot compilations |
| Make Life Smart | 5.1K | 252K | 49× | US | Smart home + robot roundups |
| The Tech Index | 283 | 23K | 81× | US | AI home robots (new, 2mo) |
| Richard's Budget Tech | 2.9K | 11K | 4× | US | Budget tech + robot dog |

### Common Content Patterns Across Found Channels

1. **Format:** "Top 10 Best X" or roundup/comparison style
2. **Voice:** AI text-to-speech (ElevenLabs or similar) — neutral, informative
3. **Visuals:** Product stock footage + manufacturer demo clips + B-roll
4. **Monetization:** Amazon affiliate links in descriptions (primary), AdSense (secondary)
5. **Thumbnails:** Bright product shots with bold text overlays ($ amount, numbers)
6. **Length:** 8–18 minutes for long-form (good for mid-roll ads)
7. **No face:** Hands-only at most, zero on-camera presence

### Known Platform Limitations

- **YouTube 403 errors** on channel about pages for unauthenticated users are consistent. Always fall back to SocialBlade for subs.
- **YouTube search results** in web_extract are truncated and include mixed recommendations. Parse carefully — the actual video results are mixed with sidebar suggestions.
- **SocialBlade** sometimes returns "Not Found" for channels with non-standard handles. Use the channel ID format (`/youtube/c/UC...`) instead of handle format.
- **SponsorRadar** only indexes channels with detected brand deals. Small channels (<1K subs) may not appear.

### Verification Sequence (Quickest Path)

For each candidate channel found in search results:

1. `web_extract(url="https://socialblade.com/youtube/handle/[handle]")` → get subs, views, videos
2. If SocialBlade fails, try `web_extract(url="https://www.youtube.com/@[handle]/about")` or `web_extract(url="https://www.youtube.com/@[handle]/videos")` → extract whatever is visible
3. Search for channel name with "subscribers views" to find recent mentions
4. Check a specific video page `web_extract(url="https://www.youtube.com/watch?v=[id]")` → view count, channel name, upload date
