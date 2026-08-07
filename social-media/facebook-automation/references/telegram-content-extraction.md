# Telegram Content Extraction for Facebook Posts

When auto-posting forex/trading pages, sourcing chart images from Telegram signal channels is a common need (e.g. TCHANNEL at `t.me/tchannelt68`).

**Three approaches tested:**

| Approach | Ease | Auth Required | Result |
|----------|------|---------------|--------|
| Telethon (MTProto) | ❌ Hard | ✅ Phone login | Codes expire too fast on Termux |
| HTTP `og:image` scrape | ✅ Easy | ❌ | Only gets channel logo, not post content |
| Chromium Selenium screenshot | ✅ Medium | ❌ | ✅ **Works** — captures actual chart images |

## Approach: Chromium Screenshot (Recommended)

### Setup

```bash
# Install dependencies
pkg install chromium xorg-server-xvfb
pip install selenium
```

### Required Chromium Flags

On Termux Android, Chromium needs `--single-process` and `--no-zygote` — without these the renderer sandbox blocks all network calls and only `about:blank` loads.

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument("--single-process")    # REQUIRED
options.add_argument("--no-zygote")         # REQUIRED with --single-process
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1280,900")
options.binary_location = "/data/data/com.termux/files/usr/lib/chromium/chrome"

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(
        "/data/data/com.termux/files/usr/bin/chromedriver"),
    options=options)
driver.set_page_load_timeout(30)
```

### Capture Post Images

```python
import os, time

# Start Xvfb before running: Xvfb :99 -screen 0 1280x900x24
os.environ['DISPLAY'] = ':99'

CHANNEL = "tchannelt68"
post_ids = [4495, 4496, 4497, 4498, 4502, 4503, 4504, 4507]  # from channel

outdir = "~/tchannel_images"
os.makedirs(outdir, exist_ok=True)

for pid in post_ids:
    url = f"https://t.me/{CHANNEL}/{pid}?embed=1"
    driver.get(url)
    time.sleep(3)
    fname = f"{outdir}/{pid}.png"
    driver.save_screenshot(fname)
    print(f"Saved: {fname} ({os.path.getsize(fname)//1024}KB)")

driver.quit()
```

### Post to Facebook

Upload the captured chart images to the fanpage:

```python
import requests
PAGE_TOKEN = get_fresh_page_token()  # see facebook-automation skill

caption = "📊 Gold Price Action — Daily Analysis\n\nKey levels visible on chart.\n#Forex #Gold"
with open(f"{outdir}/4504.png", 'rb') as f:
    files = {'source': ('chart.png', f, 'image/png')}
    data = {'message': caption, 'access_token': PAGE_TOKEN}
    r = requests.post(
        f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos",
        files=files, data=data)
```

## Notes

- Telegram web preview (`t.me/s/`) only shows channel avatar as og:image
- Individual post pages (`t.me/channel/post_id`) show the actual media
- `embed=1` parameter gives a cleaner page layout for screenshots
- Images are small (9-13KB from og:image, ~200KB from screenshot) — good enough for Facebook
- Post images together with text analysis for higher engagement
