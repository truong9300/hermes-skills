---
name: facebook-automation
description: "Facebook fanpage automation via Graph API — posting, scheduling, multi-page management, affiliate integration, and monetization strategy"
version: 1.0.0
author: Hermes Agent + user experience
license: MIT
platforms: [linux, macos, android]
prerequisites:
  packages: [python3]
  env_vars: [FB_USER_TOKEN]
metadata:
  hermes:
    tags: [facebook, fanpage, social-media, automation, graph-api, affiliate]
---

# Facebook Fanpage Automation

Automate Facebook fanpage posting via the Graph API. Used for content scheduling, multi-page management, affiliate marketing, and scaling to monetization.

## Prerequisites

### One-Time Setup (user does this, NOT agent)

1. Go to [developers.facebook.com/apps](https://developers.facebook.com/apps)
2. Create an app (type: **Business**) or use existing
3. Add product: **Facebook Page API**
4. Under **Use Cases → Pages API**, add permissions:
   - `pages_manage_posts` (required for posting)
   - `pages_read_engagement` (required for reading feed)
   - `pages_show_list` (required to list pages)
5. Go to **Tools → Access Token Tool** → **Generate** → grant permissions → copy token
6. To get page-specific token: `GET /v22.0/me/accounts` with user token → extract each page's `access_token`

### Token Management

**CRITICAL: Page tokens expire and become undecryptable. Always derive them dynamically:**

```python
# Get fresh page token from user token at runtime
def get_page_token(user_token, page_id):
    import requests, json
    r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={user_token}")
    for p in r.json().get("data", []):
        if p["id"] == page_id:
            return p["access_token"]
    return None
```

Never hardcode page tokens — they decay within hours. Only hardcode the long-lived **user token**.

### Permissions Checklist

Before posting, verify permissions exist:

```bash
curl -s "https://graph.facebook.com/v22.0/me/permissions?access_token=$USER_TOKEN"
```

Required: `pages_manage_posts: granted`, `pages_read_engagement: granted`, `pages_show_list: granted`

---

## Posting Text Content

### Single Post

```python
import urllib.request, urllib.parse, json

data = urllib.parse.urlencode({
    "message": "Post content here",
    "access_token": page_token,
}).encode()

req = urllib.request.Request(
    f"https://graph.facebook.com/v22.0/{page_id}/feed",
    data=data, method="POST"
)
resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
# resp["id"] contains the post ID
```

### Post with Image (URL)

```python
import requests
r = requests.post(
    f"https://graph.facebook.com/v22.0/{page_id}/photos",
    data={
        "url": "https://example.com/image.jpg",
        "message": "Post text here",
        "access_token": page_token,
    }
)
```

### Post with Image (Local File Upload)

For local images (charts, screenshots from Telegram, etc.) use multipart upload:

```python
import requests
with open('/path/to/chart.png', 'rb') as f:
    files = {'source': ('chart.png', f, 'image/png')}
    data = {'message': 'Post caption', 'access_token': page_token}
    r = requests.post(
        f"https://graph.facebook.com/v22.0/{page_id}/photos",
        files=files, data=data)
# Response: {"id": "PAGEID_POSTID"}
```

### Post with Video

```python
requests.post(f"https://graph.facebook.com/v22.0/{page_id}/videos",
    data={"description": "...", "access_token": page_token},
    files={"source": open("video.mp4", "rb")})
```

### Response Format

Success: `{"id": "PAGEID_POSTID"}`
Error: `{"error": {"message": "...", "code": 190|200|10}}`

### Error Codes Quick Reference

| Code | Meaning | Fix |
|------|---------|-----|
| 190 | Token invalid/expired | Re-generate token from Graph API Explorer |
| 200 | Missing permission | Grant `pages_manage_posts` + `pages_read_engagement` |
| 10 | Wrong token type | Use page token, not user token, for page feed posts |
| 3 | App capability missing | Update app permissions in dashboard |
| 100 | Bad request | Check content encoding (UTF-8 unicode safe?) |

---

## Chromium on Termux for Content Extraction

When scraping Telegram channels or other web sources for chart/ image content on Termux Android, Chromium needs special flags to work around the renderer sandbox blocking network calls.

### Required Flags

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument("--single-process")    # REQUIRED: sandbox blocks network without this
options.add_argument("--no-zygote")         # REQUIRED with --single-process
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.binary_location = "/data/data/com.termux/files/usr/bin/chromium-browser"

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(
        "/data/data/com.termux/files/usr/bin/chromedriver"),
    options=options)
```

Without `--single-process`, Chromium opens but only renders `about:blank` — every real URL times out.

### Virtual Display (Xvfb)

On headless Termux, start a virtual framebuffer before launching Selenium:

```bash
Xvfb :99 -screen 0 1280x900x24
DISPLAY=:99 python3 your_script.py
```

### Channel Post Capture Pattern

```python
# Download chart images from public Telegram channels
img_path = f"/tmp/post_{post_id}.png"
driver.get(f"https://t.me/{channel_name}/{post_id}")
time.sleep(3)
driver.save_screenshot(img_path)

# Then upload to Facebook via /photos endpoint
```

See `templates/telegram-channel-extractor.py` and `templates/ainews-autopost.py` for complete examples.

---

## Multi-Page Management

```python
import requests, json

user_token = "EAAU..."  # long-lived user token
r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={user_token}")
pages = r.json().get("data", [])

for page in pages:
    print(f"{page['name']}: {page['id']} — token={page['access_token'][:20]}...")
    # Post to each page
    requests.post(f"https://graph.facebook.com/v22.0/{page['id']}/feed",
        data={"message": content, "access_token": page['access_token']})
```

---

## Scheduling with Cron

Set up on a 24/7 VPS (Oracle free tier, Hetzner, etc.):

```bash
# Cron syntax (UTC)
0 0 * * * cd /home/user && python3 /home/user/script.py >> /home/user/script.log 2>&1
```

Always run as a background process that produces no output on success. Use `--cron` flag or `exit(0)` to suppress errors for "no capacity" / "normal failure" states. Only send output to cron when there's an actual alert.

### VPS Logging Pattern

```python
LOG_FILE = os.path.expanduser("~/script.log")
def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{ts}] {msg}\n")
```

---

## Affiliate Marketing Integration

Embed affiliate links naturally in posts. For forex brokers:

```python
content = f"""📊 MARKET ANALYSIS — {date}

...content...

💸 Trade with a trusted broker: [Broker Name] — low spreads, fast withdrawals.
👉 Sign up: https://your.affiliate.link

#Forex #Trading
"""
```

Affiliate strategies by niche:
- **Forex** (South Africa focus): Exness, eToro, IC Markets — CPA $200-500/client
- **AI/Tech**: Tool affiliate (Jasper, Midjourney, etc.)
- **Crypto**: Exchange affiliate (Binance, Bybit)

---

## Monetization Strategy

### Facebook Content Monetization Requirements

| Metric | Threshold |
|--------|-----------|
| Followers | 5,000+ |
| Watch time (60 days) | 60,000 minutes OR 30,000 one-minute views on 3-min+ videos |
| Account age | 3+ months |
| Stars (tipping) | 500 followers (30 days) |

### RPM by Market

| Market | CPM (est.) |
|--------|-----------|
| 🇺🇸 USA | $20-30 |
| 🇯🇵 Japan | $8-12 |
| 🇰🇷 Korea | $6-10 |
| 🇿🇦 South Africa | ~$4 |
| Global avg | ~$6.59 |

### Monetization Path

1. Start with **affiliate marketing** (no follower minimum) → immediate $$$
2. Build to **5K followers** → enable in-stream ads
3. Scale to **10K followers** → fan subscriptions, brand deals
4. Key: original content, consistent posting, avoid reup

---

## Facebook Approval Process

- After getting token with `pages_manage_posts`, the app may require **App Review** before posting works
- The "Openclaw" app can do development-mode testing for the admin account
- For production/live: submit for review
- Standard review takes 1-7 days

---

## Known Pitfalls

### Page Token Decay

Page tokens from `me/accounts` can become undecryptable. **Always get fresh tokens** from the user token at runtime. Never hardcode page tokens into scripts.

### Post Not Showing (Hidden from Non-Followers)

If API returns `{"id": "..."}` but post doesn't appear on page or is hidden from non-followers:
- Page may have publishing restrictions or be in **New Pages Experience** mode
- Many API endpoints are **blocked on New Pages Experience**: search, page likes, page follows all return error code 200 (subcode 2069030 / 2069033):
  - `"Không hỗ trợ trải nghiệm Trang mới"` (does not support New Pages Experience)
  - `"Tính năng không dùng được trên trải nghiệm Trang mới"` (feature unavailable on New Pages Experience)
- Content may be flagged as spam (especially with links)
- New/low-activity pages often have posts hidden from non-followers by default

**Fix — try photo posts instead of text-only:**
Photo posts via `/{page-id}/photos` endpoint typically show up better than text-only `/feed` posts. Use URL-based upload:
```python
requests.post(f"https://graph.facebook.com/v22.0/{page_id}/photos",
    data={"url": img_url, "message": "Caption text", "access_token": page_token})
```

**Fix — post via browser (real user session) for maximum visibility:**
API-based posts may be suppressed on new pages. Browser-based posting (Selenium/Playwright) mimics a real user and avoids suppression. However:
- **Termux Selenium hits Arkose Labs CAPTCHA** — Facebook detects automated Chrome on Android/ARM and throws a hard Arkose Labs MatchKey CAPTCHA. No bypass available. Not viable for automated login.
- **Windows VPS with Playwright** — reliable alternative. Install Playwright + Chromium, login once (may need manual 2FA approval), save browser profile. Subsequent runs from the same trusted profile avoid CAPTCHA.

### UTF-8 Encoding

Always encode messages as UTF-8. Use `urllib.parse.urlencode()` which handles it. For special characters, test with simple ASCII first, then add unicode.

### 400 Bad Request on Long Posts

Keep posts under ~5000 characters. For longer content, use Facebook Notes or shorten.

### Personal Timeline — Impossible via Automation

Posting to a personal Facebook timeline is not achievable through any automated method:
- **Graph API**: Requires `publish_to_actions` permission which Facebook no longer grants to new apps
- **Selenium**: Facebook's heavy JavaScript crashes the renderer on low-resource devices (Termux Android). Even `mbasic.facebook.com` and `touch.facebook.com` redirect to the full site
- **curl/requests**: Facebook blocks non-browser user agents with an "unsupported browser" interstitial

**User-facing guidance**: The user must post manually from the Facebook app, or use the API-driven **fanpage** posting (which works) and manually share page posts to their personal timeline.

---

## Testing Flow

```bash
# 1. Verify token works
curl -s "https://graph.facebook.com/v22.0/me?access_token=$USER_TOKEN"

# 2. List pages
curl -s "https://graph.facebook.com/v22.0/me/accounts?access_token=$USER_TOKEN"

# 3. Post simple test
curl -s -X POST "https://graph.facebook.com/v22.0/PAGE_ID/feed" \
  -d "message=Test post" \
  -d "access_token=$PAGE_TOKEN"

# 4. Check the post
curl -s "https://graph.facebook.com/v22.0/PAGE_POST_ID?access_token=$USER_TOKEN"
```
