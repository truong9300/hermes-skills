# Facebook Page Auto-Posting via Graph API

## Overview
Python script + cron for automatically posting content to Facebook pages using the Graph API. Works from any server with Python. Used for Forex 4 Daily (forex market analysis) and AI News Daily (AI/tech news digest).

## Architecture

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  user_token   │────▶│  /me/accounts    │────▶│  page_token      │
│  (long-lived) │     │  (list all pages)│     │  (dynamic fetch) │
└──────────────┘     └──────────────────┘     └──────────────────┘
                                                         │
                                                    POST /page/feed
                                                         │
                                                         ▼
                                                  Facebook Page
```

## Critical Implementation Detail

**Page tokens expire and can return "The access token could not be decrypted" (HTTP 400 / code 190).**
The fix is to **always fetch the page token dynamically** from the user token at runtime, never hardcode a page token:

```python
def get_page_token():
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None
```

## Facebook Developer Setup

1. Create app at [developers.facebook.com/apps](https://developers.facebook.com/apps)
2. Add use case: **Pages API** → Add `pages_manage_posts` + `pages_read_engagement`
3. Get User Token from [developers.facebook.com/tools/access_token](https://developers.facebook.com/tools/access_token/) OR Graph API Explorer
4. Store the **User Token** (not page token) in the script — page token is derived dynamically

## Permission Checklist

The user token must have these permissions granted:
- ✅ `pages_manage_posts` (posting)
- ✅ `pages_read_engagement` (reading)
- ✅ `pages_show_list` (listing pages)
- ❌ `pages_manage_pages` (not needed for posting)

Verify with:
```bash
curl -s "https://graph.facebook.com/v22.0/me/permissions?access_token=$TOKEN"
```

## Page Creation

For a new page, create manually at [facebook.com/pages/create](https://facebook.com/pages/create). API-based creation requires correct category ID mapping and is unreliable.

## Auto-Post Cron (VPS)

Two cron jobs on VPS Osaka (UTC):
```
0 0 * * * cd /home/opc && python3 /home/opc/forex-autopost.py     # 7:00 VN — Forex
0 13 * * * cd /home/opc && python3 /home/opc/ainews-autopost.py   # 20:00 VN — AI News
```

Both scripts follow the same pattern:
1. Fetch fresh content (RSS feeds or market data APIs)
2. Build formatted post content
3. Get page token dynamically from user token
4. POST to `/{page_id}/feed`

## Essential Script Pattern

```python
import urllib.request, urllib.parse, json, os
from datetime import datetime

USER_TOKEN = "EAA..."  # Long-lived user token — store securely
PAGE_ID = "123456..."

def get_page_token():
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    data = json.loads(urllib.request.urlopen(url, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None

def post(content):
    token = get_page_token()
    if not token:
        return False
    data = urllib.parse.urlencode({
        "message": content, "access_token": token
    }).encode()
    req = urllib.request.Request(
        f"https://graph.facebook.com/v22.0/{PAGE_ID}/feed",
        data=data, method="POST")
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return resp.get("id")
```

## Hashtag Strategy

- **Forex page:** `#Forex #ForexTrading #USDZAR #EURUSD #Gold #SARB #CPI`
- **AI News page:** `#AI #ArtificialIntelligence #TechNews #OpenAI #MachineLearning`
- Target audience keywords (e.g. `#ZAR` for South African audience)

## Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| **Stale page token** | HTTP 400, "The access token could not be decrypted" | Always derive from user token at runtime |
| **Malformed token in shell** | Token truncation | Use Python directly, not shell variable interpolation |
| **Content too long** | HTTP 400, vague error | Keep posts under 5000 chars |
| **Missing permissions** | HTTP 200, "Application does not have the capability" | Add `pages_manage_posts` in app settings |
| **Page not published** | API fails silently | Ensure page is published (not draft) |

## Monetization Requirements (2026)

| Program | Requirements | Available in SA? |
|---------|-------------|-----------------|
| Content Monetization (ads) | 5K followers + 60K watch min/60 days + invite | ✅ Yes |
| Stars (fan tips) | 500 followers, 30 days | ✅ Yes |
| Fan Subscriptions | 10K followers + engagement | ✅ Yes |
| Brand Collaborations | No minimum (traffic-based) | ✅ Yes |
| Creator Fast Track | US/Canada only, 20K+ on IG/YT/TikTok | ❌ No |

## CPM Comparison by Market

| Market | CPM | Best Niche | Language |
|--------|-----|------------|----------|
| 🇺🇸 US | $20-30 | Finance, AI, News | English |
| 🇯🇵 Japan | $8-12 | Tech, Gaming | Japanese |
| 🇿🇦 South Africa | ~$4 | Forex, Finance | English |
| 🇰🇷 Korea | $6-10 | Tech, K-Culture | Korean |

## Related Files

- `~/.local/bin/forex-autopost.py` — Forex market auto-post script
- `~/.local/bin/ainews-autopost.py` — AI news auto-post script
