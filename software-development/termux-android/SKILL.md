---
name: termux-android
description: "Android Termux environment — package management, Hermes installation, browser automation (Chromium + Selenium + Xvfb), ffmpeg pipelines, and cron persistence."
tags: [termux, android, browser-automation, selenium, chromium, xvfb, hermes]
platforms: [android]
---

# Termux Android

Android Termux is a Linux environment on mobile. Has full Hermes Agent support, Python, ffmpeg, and crucially — **Chromium browser with Selenium automation** via Xvfb virtual display.

## Browser Automation (Chromium + Selenium)

Termux has Chromium available from the `x11` repo with ChromeDriver built-in. Combined with Xvfb (virtual framebuffer), this enables **full browser automation** without a physical display.

### Setup

```bash
# Chromium is already installed via x11 repo
pkg install -y xorg-server-xvfb python3-pip

# Install Selenium
pip install selenium

# Verify Chromium
chromium-browser --version          # Chrome 138+
chromedriver --version              # ChromeDriver matching version
```

### Usage

Two approaches — **prefer the `--single-process` method** (faster, no xvfb overhead):

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--disable-gpu')
options.add_argument('--single-process')     # CRITICAL for Termux
options.add_argument('--no-zygote')          # CRITICAL for Termux
options.binary_location = '/data/data/com.termux/files/usr/lib/chromium/chrome'

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(
        '/data/data/com.termux/files/usr/bin/chromedriver'
    ),
    options=options
)
driver.set_page_load_timeout(30)
driver.get('https://example.com')
print(driver.title)
driver.quit()
```

**Why `--single-process` + `--no-zygote` are REQUIRED on Termux:**  
Android's security model sandboxes the Chromium renderer process, blocking its network access. Without these flags, `about:blank` works but every real URL times out with "Timed out receiving message from renderer". These flags force Chromium to run everything in a single process, bypassing the sandbox.

**Fallback (if the above doesn't work or for pages that detect headless):**

```bash
pkg install xorg-server-xvfb
xvfb-run python3 script.py
```

### Use Cases

| Task | Works? | Notes |
|------|--------|-------|
| Headless page load | ✅ | Use `xvfb-run` |
| Login to sites | ✅ | Form fill + click |
| Scrape dynamic content | ✅ | |
| Facebook login | ⚠️ | Hits Arkose Labs CAPTCHA — see Pitfalls |
| YouTube upload | ✅ | |
| Puppeteer | ⚠️ | Needs Node.js, use Selenium instead |

### Pitfalls

- **Chromium binary is NOT `chromium`** — use `chromium-browser` (script) or the actual binary at `/data/data/com.termux/files/usr/lib/chromium/chrome`
- **Headless mode timeout** — Chromium built for X11 may not work in pure headless (`--headless`) mode alone. Always use `xvfb-run` wrapper.
- **Selenium Manager blocks Android** — Selenium 4.x includes Selenium Manager which throws `Unsupported platform/architecture combination: android/aarch64`. **Fix:** always pass `Service(executable_path=...)` explicitly to bypass Selenium Manager's driver-finding logic.
  ```python
  from selenium.webdriver.chrome.service import Service
  service = Service(executable_path="/data/data/com.termux/files/usr/bin/chromedriver")
  driver = webdriver.Chrome(service=service, options=options)
  ```
- **Memory constraints** — Chromium is ~600MB installed. Running it with Selenium + page takes ~200-400MB RAM. Monitor `free -h`.
- **Timeouts on slow pages** — Facebook/sites with media can take 15-30s. Use Xvfb (not `--headless`) for slow-loading JavaScript-heavy sites.\n- **Facebook login triggers Arkose Labs CAPTCHA** — Facebook detects Selenium/Chromium automation and throws an Arkose Labs MatchKey CAPTCHA challenge. The page shows `"This helps us combat harmful conduct..."` with no interactive form fields or inputs. This is **not bypassable** through Selenium tricks (user-agent, profile paths, stealth plugins all fail on Termux). The only viable workaround is a **trusted browser profile** saved from a successful manual login on a full desktop (Windows/macOS).\n- **`--enable-unsafe-swiftshader`** — Add this flag for pages that need WebGL (e.g. Oracle Cloud IDCS login). Without it Chrome emits `Automatic fallback to software WebGL has been deprecated` warnings and some JS frameworks (Oracle JET, RequireJS) fail to render completely.

## Disk Cleanup

Termux's home + system share one partition. When space runs out:

1. Run `df -h /` — check if partition is full
2. Run `du -sh ~/` + `du -sh /data/data/com.termux/files/usr/` — find where space went
3. Target caches first (npm, pip, cargo) — see `references/disk-cleanup.md`

Key packages that eat space: python3.13 (~930M), chromium (~575M), rust (~510M), node_modules (~500M).

## Hermes on Termux

### Browser Tool Support

The Hermes `browser` toolset on Termux Android has limitations:
- `browser_navigate` + browser tools use Playwright's bundled Node.js, which requires modern GLIBC (not available on Termux)
- **Workaround:** Use Selenium directly (as above) from Python scripts or via `execute_code` tool for browser tasks

### Cron Persistence

Termux cron jobs survive while the Hermes gateway process runs. For persistent cron across device reboots:
- Use Termux:Boot (add-on app) to auto-start Hermes on device boot
- Or use the VPS backup cron (see `oracle-cloud-vps` skill)

### Memory

Termux Hermes + cron: ~100MB. With Chromium loaded: ~400-600MB. Keep this in mind when running browser tasks concurrently with Hermes.
