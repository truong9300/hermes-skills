---
name: facebook-fanpage-automation
description: Automate Facebook fanpage content posting via Graph API — text posts, images, affiliate links. Supports multiple pages, dynamic token refresh, and cron scheduling on VPS.
version: 1.1.0
author: Hermes Agent
tags: [facebook, fanpage, graph-api, content-automation, affiliate-marketing]
---

# Facebook Fanpage Automation

Automate daily content posting to Facebook fanpages using the Graph API. Used for:
- Forex/ trading signal pages
- AI/news curations
- Any English-language content page targeting monetization

## ⚠️ Primary Workflow: Manual Copy-Paste (VS Automation)

Due to Facebook's New Pages Experience suppressing API posts, the **only reliable workflow** is:

1. Hermes agent writes the content
2. User copy-pastes it to the Facebook page (app or browser)
3. Repeat daily

API automation is documented below for use as supplementary/secondary posting, but **manual posting is the default**. See `references/new-pages-visibility.md` for details.

## Prerequisites

- Facebook Developer app ("Openclaw" or custom)
- User token with `pages_manage_posts` + `pages_read_engagement` + `pages_show_list`
- Fanpage(s) created on Facebook

## Step 1: Get API Permissions

1. Go to [developers.facebook.com/apps](https://developers.facebook.com/apps)
2. Open or create a Business app
3. **Use Cases** → **Pages API** → Add `pages_manage_posts` + `pages_read_engagement` + `pages_show_list`
4. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
   - Select app → **Permissions** → add `pages_manage_posts` → **Generate Access Token**
   - Click **Get Page Access Token** → select target page → copy token

## Step 2: Get Page Tokens (Python)

```python
import json, urllib.request

USER_TOKEN = "EAAU..."  # Long-lived user token

# List all pages + get their tokens
url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
data = json.loads(urllib.request.urlopen(req, timeout=10).read())
for p in data.get("data", []):
    print(f"{p['name']}: {p['id']} — token: {p['access_token'][:20]}...")
```

## Step 3: Post Text Content

```python
import urllib.request, urllib.parse, json

def post_to_page(page_id, message, page_token):
    """Post text to a Facebook page feed."""
    data = urllib.parse.urlencode({
        "message": message,
        "access_token": page_token,
    }).encode()
    url = f"https://graph.facebook.com/v22.0/{page_id}/feed"
    req = urllib.request.Request(url, data=data, method="POST")
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return resp.get("id")  # e.g. "123456_7890123"
```

## Step 4: Dynamic Token Refresh

Page tokens expire; re-derive them from the user token before each post:

```python
USER_TOKEN = "..."  # Permanent user token
PAGE_ID = "..."

def get_fresh_page_token():
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None
```

## Step 5: Post Images (not just text)

For chart screenshots, analysis images, or branded visuals — use the `/photos` endpoint with multipart upload:

```python
import requests

# Upload image with caption
with open('chart.png', 'rb') as f:
    files = {'source': ('chart.png', f, 'image/png')}
    data = {'message': '📊 Daily Chart Analysis\n\nYour text here.', 'access_token': PAGE_TOKEN}
    r = requests.post(f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos", files=files, data=data)
```

**Important**: Use the `requests` library (not `urllib`) for multipart uploads. The `urllib` approach doesn't support `files` and `data` together. Install requests: `pip install requests`.

## Step 6: Cron Setup (VPS)

```bash
# Every morning at 7am Vietnam time (0:00 UTC on Oracle VPS)
0 0 * * * cd /home/opc && /home/opc/hermes-env/bin/python3 /home/opc/forex-autopost.py >> /home/opc/forex-autopost.log 2>&1

# For AI/news page at 8pm Vietnam time (13:00 UTC)
0 13 * * * cd /home/opc && /home/opc/hermes-env/bin/python3 /home/opc/ainews-autopost.py >> /home/opc/ainews-autopost.log 2>&1
```

**Note**: Always use the full path to the Python interpreter in cron (e.g., `/home/opc/hermes-env/bin/python3`), not just `python3`. The cron environment has a minimal PATH.

## Step 7: Track Posted Images (rotation)

Prevent re-posting the same image by maintaining a local JSON tracking file:

```python
POSTED_FILE = "~/posted_images.json"
posted = set()
if os.path.exists(POSTED_FILE):
    with open(POSTED_FILE) as f: posted = set(json.load(f))

available = [f for f in image_list if f not in posted]
choice = available[0]  # FIFO rotation
posted.add(choice)
with open(POSTED_FILE, "w") as f: json.dump(list(posted), f)
```

When all images are used, reset the tracker so the cycle restarts.

## Pitfalls

- **Token expiry**: Page tokens expire every ~60 days. Store the USER token (longer-lived) and derive page tokens dynamically.
- **Permission issues**: Error `(#200) pages_manage_posts` → the app doesn't have the permission. Fix in Facebook Developer → Use Cases → Pages API.
- **Special characters**: URL-encode the message. Non-ASCII characters (emoji, Vietnamese) need proper encoding.
- **Rate limiting**: 200 API calls/hour per user token. Spread posts across pages if managing many.
- **New Pages Experience — posts invisible to non-followers**: Facebook suppresses API-made posts from non-followers on pages of ANY size (confirmed on 3K+ follower pages). Manual/browser posts work, API posts do not. The only reliable workaround is manual copy-paste. See `references/new-pages-visibility.md`.
- **Page category matters**: Wrong category suppresses reach. Financial Services, Politics, and Health categories trigger stricter algorithmic scrutiny. Set the correct category (e.g., "Science & Tech" for an AI news page). However, category alone does NOT make posts visible to non-followers — you still need followers + engagement.
- **Facebook detects AI images**: Images from FAL, Midjourney, etc. may get an "AI-generated" label which suppresses reach. Use real screenshots (browser screenshots of Google News, news sites) instead. See `references/screenshot-posting.md`.
- **Selenium login blocked by CAPTCHA**: Facebook uses Arkose Labs MatchKey to block automated browser logins on Termux and VPS. Use Graph API instead of Selenium for posting.
- **Affiliate link detection**: Facebook scrapes and flags links in posts. For new pages, avoid links entirely for first few posts. Use URL shorteners or link-in-bio pattern instead.
- **Page rename**: Cannot rename pages via API without the `pages_manage_metadata` permission (not commonly granted). Rename manually: Edit Page → Settings → Page Info → Name.
- **Page naming**: Avoid buzzwords like "AI", "Crypto", "Bitcoin" in page names. These are oversaturated and users actively avoid them. Choose neutral, memorable names.

## Affiliate Integration

Add broker/shopping affiliate links naturally in the post body:

```
💸 Trade with a trusted broker: Exness — low spreads, fast withdrawals.
👉 Sign up: https://one.exnessonelink.com/a/YOURID?source=app
```

**Best practice for new pages**: Place affiliate links in the page bio/description, not in posts, until the page has 5+ organic posts and some engagement. Facebook's algorithm penalizes new pages that post external links too early.

## Image Cropping (Telegram Chart Screenshots)

When sourcing chart images from Telegram channels (t.me/s/channelname), Chromium screenshots capture UI chrome. Crop parameters for MT4/5 mobile screenshots (1050×741 px):

```python
from PIL import Image
img = Image.open("screenshot.png")
w, h = img.size
cropped = img.crop((5, 138, w - 5, h - 205))  # (left, top, right, bottom)
cropped.save("chart_only.png")
```

These crop values remove: header toolbar (138px top), navigation bar + Android buttons (205px bottom), and thin side borders (5px each).

## Multi-Page Management

```python
# List all pages and post to each
for page in pages:
    token = get_fresh_page_token(page["id"])
    post_to_page(page["id"], content, token)
```

## Chromium on Termux (Selenium)

For scraping Telegram public channels or any web content requiring JavaScript rendering on Android.

### Critical Chrome Flags

The following flags are **mandatory** on Termux/Android — without them the renderer sandbox blocks all network access and every page load times out with `"Timed out receiving message from renderer"`. Only `about:blank` loads without these flags:

- `--single-process` — disables sandbox process separation (required for network access)
- `--no-zygote` — prevents zygote process (required on Android)

### Chromedriver Path

Selenium Manager does not support Android aarch64. You must provide the driver path explicitly:

```python
from selenium.webdriver.chrome.service import Service

service = Service("/data/data/com.termux/files/usr/bin/chromedriver")
driver = webdriver.Chrome(service=service, options=options)
```

Without this, Selenium throws `"Unsupported platform/architecture combination: android/aarch64"`.

### Xvfb Setup (Background Process)

Xvfb must run as a **background process** before launching Chromium. Use Hermes' `background=true`:

```bash
# Inside Hermes terminal with background=true:
Xvfb :99 -screen 0 1280x900x24

# Then in a separate foreground command:
DISPLAY=:99 python3 your_script.py
```

Do NOT use shell-level `&` backgrounding in foreground terminal calls — Hermes blocks it. Use `terminal(background=true)` instead.

### Full Working Snippet

```python
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

options = Options()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--single-process")        # REQUIRED
options.add_argument("--no-zygote")              # REQUIRED
options.add_argument("--window-size=1280,900")
options.binary_location = "/data/data/com.termux/files/usr/bin/chromium-browser"

service = Service("/data/data/com.termux/files/usr/bin/chromedriver")
driver = webdriver.Chrome(service=service, options=options)
driver.set_page_load_timeout(30)

driver.get("https://t.me/tchannelt68/4504")
time.sleep(3)
driver.save_screenshot("chart.png")
driver.quit()
```

## Telegram Content Sourcing

For downloading chart images from public Telegram channels (e.g., TCHANNEL for forex trading plans):

### Method 1: Chromium Screenshot (simplest)
Open individual post pages with Selenium + Chromium, take a screenshot, then crop:

```python
driver.get(f"https://t.me/{channel}/{post_id}")
driver.save_screenshot("chart.png")
# Crop: img.crop((5, 138, w-5, h-205)) for MT4/5 mobile screenshots
```

### Method 2: Telethon (MTProto, requires user phone)
```python
from telethon import TelegramClient
client = TelegramClient("session", api_id, api_hash)
await client.start(phone=phone)
channel = await client.get_entity("tchannelt68")
async for msg in client.iter_messages(channel, limit=10):
    if msg.media and hasattr(msg.media, 'photo'):
        await client.download_media(msg, f"post_{msg.id}.jpg")
```
