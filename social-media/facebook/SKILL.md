---
name: facebook
description: "Facebook Graph API — fanpage management, posting, messaging, monetization."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, android]
metadata:
  hermes:
    tags: [facebook, social-media, fanpage, graph-api, content-publishing]
---

# Facebook — Graph API Fanpage Management

Manage Facebook pages via the Graph API. Post content, manage messages, and monetize niche pages.

## Prerequisites

### Facebook App
A Facebook App is required (any tier works — even a basic dev app):

1. Go to https://developers.facebook.com/apps → **Create App** → **Business**
2. Add **Pages API** product → configure **pages_manage_posts** + **pages_read_engagement** permissions
3. In **Use Cases** → **Pages API** → **Add** the required permissions

### Getting a Page Access Token

**Via Graph API Explorer** (easiest):
1. https://developers.facebook.com/tools/explorer/
2. Select your app → click **Generate Access Token**
3. Grant permissions when prompted
4. Click **Get Page Access Token** → select your page → copy token

**Via API** (once you have a User Token):
```bash
# Get user token first
USER_TOKEN="your-user-token"

# List pages and get page tokens
curl -s "https://graph.facebook.com/v22.0/me/accounts?access_token=$USER_TOKEN" | python3 -m json.tool
```

## Basic Operations

### Post to Page Feed
```bash
PAGE_TOKEN="your-page-token"
PAGE_ID="your-page-id"

CONTENT=$(python3 -c "
import urllib.parse
text = '''Your post content here'''
print(urllib.parse.quote(text))
")

curl -s -X POST "https://graph.facebook.com/v22.0/$PAGE_ID/feed" \
  -d "message=$CONTENT" \
  -d "access_token=$PAGE_TOKEN"
```

### Check Current Permissions
```bash
curl -s "https://graph.facebook.com/v22.0/me/permissions?access_token=$USER_TOKEN"
```

## Required Permissions

| Permission | Purpose | How to Add |
|------------|---------|-----------|
| `pages_manage_posts` | Create, edit, delete page posts | App Dashboard → Use Cases → Pages API |
| `pages_read_engagement` | Read page insights, comments | Same as above |
| `pages_show_list` | List user's pages | Default granted |
| `pages_messaging` | Read/reply to messages | Requires app review |

## Monetization for Niche Pages

Common monetization paths:

| Strategy | How | Payout |
|----------|-----|--------|
| **In-stream ads** | 10K followers + 600K watch minutes | Facebook pays per ad view |
| **Broker affiliate** | Refer traders to eToro/Exness/IC Markets | $200-500 per FTD |
| **Digital products** | Sell signals, courses, indicators through page | Keep 100% minus payment fee |
| **Ad leads funnel** | Run Traffic ads → landing page → email capture | COS leads to backend offer |

## Content Strategy by Niche

### Forex / Trading Pages
- Daily market analysis in English
- Trade signals with clear entry/stop/target
- Educational content (beginners welcome)
- Target peak trading hours (London/NY overlap 13:00–17:00 UTC)

### African Audience (South Africa, Nigeria, Kenya)
- Include **USD/ZAR**, **USD/NGN** analysis (local pairs drive engagement)
- Mention SARB, Central Bank decisions
- Use simple English — many readers are non-native
- Post during SA business hours (06:00–14:00 UTC)

## Scripts & Templates

| File | Description | When to use |
|------|-------------|-------------|
| `scripts/fb-manager.py` | Selenium-based login + post | Termux Android with Chromium installed |
| `templates/fb-post.sh` | curl + Graph API posting (lightweight) | Production cron jobs, no browser needed |

Usage:
```bash
# Browser-free cron posting via Graph API
export FB_USER_TOKEN="EAA..."
bash skill_view(name='facebook', file_path='templates/fb-post.sh')

# Or with page token directly
export FB_PAGE_TOKEN="EAA..."
bash ./templates/fb-post.sh "Post content here"
```

## Pitfalls

- **Token expires every 60 days** — set a reminder to refresh
- **Stale page token: HTTP 400 "could not be decrypted"** — occurs when a page token is saved in a script and reused later. Fix: derive page token from user token at runtime every time (GET /me/accounts → extract page access_token)
- **`#200` permission error** — the token does not have the required permission. Re-grant via Graph API Explorer
- **Rate limits** — 200 calls per hour per user. For scheduled posts, ok; for bulk operations, implement backoff
- **Facebook blocks curl/Python headers** — use a realistic mobile User-Agent string for direct HTTP calls
- **User Token ≠ Page Token** — User Token lists pages; Page Token ACTS as the page. Always use the page token for feed operations
- **southeast-asian user preference** — brief, action-oriented, no verbose explanations when a command works
