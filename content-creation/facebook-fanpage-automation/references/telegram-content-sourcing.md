# Sourcing Content from Telegram Channels for Facebook

## Approach 1: Graph API (recommended for text)

Use the Facebook Graph API directly (see SKILL.md). No browser needed.

## Approach 2: Downloading Images from Public Telegram Channels

```python
import requests, re, os

CHANNEL = "tchannelt68"  # Public channel username
post_id = "4495"  # From channel URL: t.me/channel/4495

# Get the individual post page
url = f"https://t.me/{CHANNEL}/{post_id}"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
r = requests.get(url, headers=headers)

# Extract og:image (channel avatar — NOT the post media)
og = re.search(r'property="og:image"[^>]*content="([^"]*)"', r.text)
if og:
    img_url = og.group(1)
    # Download
    img_r = requests.get(img_url, headers=headers)
    with open(f"{post_id}.jpg", 'wb') as f:
        f.write(img_r.content)
```

**Limitation:** `og:image` on Telegram post pages returns the channel avatar, not the post's actual media. The actual media is loaded dynamically via JavaScript and cannot be scraped with simple HTTP.

## Approach 3: Telegram Bot API (bot must be admin in channel)

```python
BOT_TOKEN = "..."  # Bot token from @BotFather
CHANNEL_ID = "@tchannelt68"  # Channel username

url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
# ... process updates for media
```

**Limitation:** The bot must be added as an admin to the channel.

## Approach 4: Telethon (MTProto — requires user credentials)

```python
from telethon import TelegramClient

api_id = 12345       # From my.telegram.org
api_hash = "abc123"  # From my.telegram.org
client = TelegramClient('session', api_id, api_hash)
await client.start()

channel = await client.get_entity("@tchannelt68")
async for msg in client.iter_messages(channel, limit=10):
    if msg.photo or msg.video:
        path = await msg.download_media()
        print(f"Downloaded: {path}")
```

## Approach 5: Chromium Screenshot ✅ (recommended for images)

Uses Selenium + Chromium on Termux to render the Telegram post page and take a screenshot. This captures the actual media because JavaScript loads it.

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

options = Options()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--single-process")     # REQUIRED on Termux/Android
options.add_argument("--no-zygote")           # REQUIRED on Termux/Android
options.binary_location = "/data/data/com.termux/files/usr/lib/chromium/chrome"

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service("/data/data/com.termux/files/usr/bin/chromedriver"),
    options=options
)
driver.set_page_load_timeout(30)

# Load the individual post page (use ?embed=1 for cleaner rendering)
driver.get(f"https://t.me/{CHANNEL}/{post_id}")
time.sleep(3)
driver.save_screenshot("chart.png")
driver.quit()
```

**Pitfalls:**
- The `--single-process` and `--no-zygote` flags are mandatory on Termux. Without them the renderer sandbox blocks all network access.
- Chromium on Termux is slow. Use `set_page_load_timeout(30)` and be patient (5-15s per page load).
- Telegram loads dynamically via JS. Use the full post page URL, not the feed preview.
- After capturing, crop 138px from top and 205px from bottom to remove Telegram/MT4 UI chrome (see SKILL.md Image Cropping section).

## Approach 6: Manual Forward (simplest)

Have the user forward images from Telegram to a chat where the bot lives.
The agent can then access them via the Telegram gateway.
