# Finding Faceless MMO / Side Hustle Channels (High Views, Low Subs)

## Niche Overview

Make Money Online (MMO) / Side Hustle YouTube niche:
- **CPM:** $15–20 (highest on YouTube)
- **RPM (after YouTube's cut):** $8–$12
- **Competition:** High at top (Iman Gadzhi, Mark Tilbury, Shane Hummus), but underserved at small-channel level
- **Faceless-friendly:** Yes — strong script + screen recordings / stock footage works
- **Sub-niches:** AI side hustles, passive income, work-from-home jobs, YouTube automation, digital products, freelancing

## InnerTube API Technique (No Browser Needed)

When browser tools are unavailable (e.g., Android ARM64), use the YouTube InnerTube API directly via `curl`. This requires no API key — the public web client key is embedded in YouTube's frontend.

### 1. Search for Channels by Keyword

```bash
curl -s "https://www.youtube.com/youtubei/v1/search?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8" \
  -H "Content-Type: application/json" \
  -d '{
    "context": {
      "client": {
        "clientName": "WEB",
        "clientVersion": "2.20250101.00.00"
      }
    },
    "query": "make money online side hustle passive income 2026",
    "params": "EgIQAQ%3D%3D"
  }' 2>/dev/null | python3 -c "
import json,sys
data=json.load(sys.stdin)
items=data.get('contents',{}).get('twoColumnSearchResultsRenderer',{}).get('primaryContents',{}).get('sectionListRenderer',{}).get('contents',[])
for section in items:
    results=section.get('itemSectionRenderer',{}).get('contents',[])
    for item in results:
        vr=item.get('videoRenderer',{})
        if vr:
            print(f'{vr.get(\"videoId\",\"\")}|{vr.get(\"ownerText\",{}).get(\"runs\",[{}])[0].get(\"text\",\"\")}|{vr.get(\"ownerText\",{}).get(\"runs\",[{}])[0].get(\"navigationEndpoint\",{}).get(\"browseEndpoint\",{}).get(\"browseId\",\"\")}|{vr.get(\"viewCountText\",{}).get(\"simpleText\",\"\") or vr.get(\"viewCountText\",{}).get(\"runs\",[{}])[0].get(\"text\",\"\")}')
"
```

Output format: `videoId|channelName|channelId|viewCount`

### 2. Get Channel Metadata (Subscriber Count)

```bash
curl -s "https://www.youtube.com/youtubei/v1/browse?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8" \
  -H "Content-Type: application/json" \
  -d '{
    "context": {
      "client": {
        "clientName": "WEB",
        "clientVersion": "2.20250101.00.00"
      }
    },
    "browseId": "UC_CHANNEL_ID_HERE"
  }' 2>/dev/null | python3 -c "
import json,sys
data=json.load(sys.stdin)
try:
    md=data['header']['pageHeaderRenderer']['content']['pageHeaderViewModel']['metadata']['contentMetadataViewModel']['metadataRows']
    title=data['header']['pageHeaderRenderer']['content']['pageHeaderViewModel']['title']['dynamicTextViewModel']['text']['content']
    handle=''
    for row in md:
        for part in row.get('metadataParts',[]):
            txt=part.get('text',{}).get('content','')
            if '@' in txt and 'subscriber' not in txt.lower():
                handle=txt
            if 'subscriber' in txt.lower():
                subs=txt
    print(f'Channel: {title}')
    print(f'Handle: {handle}')
    print(f'Subscribers: {subs}')
except Exception as e:
    print(f'Error: {e}')
"
```

Key fields to extract: `subscriberCountText` (nested in `metadataRows`), `title`, handle.

### 3. Batch Check Multiple Channels

```bash
for channel_id in "ID1" "ID2" "ID3"; do
  echo "=== $channel_id ==="
  curl -s "https://www.youtube.com/youtubei/v1/browse?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8" \
    -H "Content-Type: application/json" \
    -d "{...}" | python3 -c "parse script"
  echo ""
done
```

## Search Query Patterns for MMO Niche

Effective search queries for finding high-views/low-subs channels:

| Query | Typical Results |
|-------|----------------|
| `side hustle ideas make money online passive income 2026` | Mix of big + small channels |
| `make money online side hustle faceless channel 2026` | More faceless results |
| `passive income ideas make money online side hustle faceless` | Similar |
| `side hustle income make money from home small channel` | Catches more small channels |
| `make money online passive income side hustle small channel beginners` | Filters for smaller creators |

## Verified Channel Examples (MMO / Side Hustle, Under 100K Subs)

Data verified July 2026 via InnerTube API.

| Channel | Subs | Handle | Top Video Views | Content Type |
|---------|------|--------|----------------|--------------|
| **Jack Fortune** | 6.02K | @JackFortuneChannel | 336K | AI side hustles, faceless |
| **All About Money** | 81.2K | @all_about_money_making | 2.3M | Faceless YouTube automation |
| **Blueprint to Revenue** | 69.4K | @melaniej8424 | 1.7M | Online business |
| **Jess Salemme** | 25K | @jessssalemme | 1.3M | Business/money |
| **Christina's Side Hustles** | 51K | @ChristinasSideHustles | 498K | Side hustles, career |
| **Alex Christian** | 33.4K | @alchrix | 450K | Social media/AI/MMO |
| **Syrax** | 52.3K | @syraxverse | 389K | YouTube monetization |
| **Profit Stacking Club** | 51.5K | @profitstacking | 368K | Work from home |
| **Wendy Nolan** | 58.9K | @yestodailypay | 381K | MMO/side hustles |
| **Michael Clark** | 11.4K | @FireDadMike | 244K | Side hustles, dad content |
| **she dreams all day** | 39.8K | @shedreamsallday | 152K | Passive income, introvert |
| **Side Hustle Professor** | 1.95K | @SideHustleProfessor | ~1K+ | AI + money + side hustles |

## Views-to-Subscriber Ratio Analysis

| Ratio Range | Example Channels | Signal |
|-------------|-----------------|--------|
| **50:1+** | Jack Fortune (56:1), Jess Salemme (52:1) | Extreme underserved demand |
| **20:1 – 50:1** | All About Money (28:1), Blueprint to Revenue (24:1), Michael Clark (21:1) | Strong opportunity |
| **10:1 – 20:1** | Alex Christian (13:1), Christina's Side Hustles (10:1) | Healthy |
| **< 10:1** | Syrax (7:1), Profit Stacking Club (7:1), Wendy Nolan (6:1) | Normal |

## Key Insights

1. **MMO niche has extreme ratios** because viewers search for specific problems (how to make $X) and leave after getting the answer — low incentive to subscribe.
2. **All About Money** is the standout: 5 videos, 81K subs, 2.3M views on one video. Classic example of one viral hit creating a channel.
3. **Jack Fortune** shows what a brand new channel can achieve with a strong title and thumbnail.
4. **Faceless content dominates** the high-ratio examples in this niche.
5. The **$15-20 CPM** makes even modest view counts highly profitable: 10K views/month = ~$150/month, 100K views = ~$1,500/month.

## Search Patterns vs Specific Niches

| Sub-niche | Search Query | Expected CPM |
|-----------|-------------|--------------|
| AI Side Hustles | "AI side hustle make money online 2026" | $15-18 |
| YouTube Automation | "faceless youtube channel make money" | $13-16 |
| Work From Home Jobs | "work from home jobs side hustle 2026" | $12-15 |
| Passive Income Ideas | "passive income ideas beginners 2026" | $14-18 |
| Freelancing/Gig Economy | "freelance side hustle from home" | $10-14 |

## Caution

- The InnerTube API key (`AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8`) is YouTube's public web client key — it works for unauthenticated requests. It may be rate-limited or rotated over time.
- `params: EgIQAQ%3D%3D` filters search to "videos" only. Omit for all results (channels + videos + playlists).
- This technique works when the browser tool chain is unavailable (e.g., Android ARM64, headless/CLI-only environments, SSH sessions).
