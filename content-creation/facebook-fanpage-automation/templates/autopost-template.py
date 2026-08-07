#!/usr/bin/env python3
"""
Auto Post Template — Facebook Fanpage
Copy this, replace CONFIG, and customize content generation.
Supports two modes:
  1. Text-only posts (via /feed endpoint)
  2. Image posts (via /photos endpoint) — for charts, screenshots, etc.
"""
import json, os, random
from datetime import datetime

# === CONFIG ===
USER_TOKEN = "EAAU..."
PAGE_ID = "000000000000000"
LOG_FILE = os.path.expanduser("~/autopost.log")

# === MODE SELECTION ===
POST_MODE = "text"  # "text" or "image"
IMG_DIR = os.path.expanduser("~/images")
POSTED_FILE = os.path.expanduser("~/posted_images.json")

EXNESS_LINK = "https://one.exnessonelink.com/a/YOURID?source=app"


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f: f.write(f"[{ts}] {msg}\n")
    print(f"[{ts}] {msg}")


def get_page_token():
    """Derive fresh page token from user token."""
    import urllib.request
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    data = json.loads(urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10
    ).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None


def post_text(content):
    """Post plain text to page feed."""
    import urllib.request, urllib.parse
    token = get_page_token()
    if not token:
        return None
    data = urllib.parse.urlencode({"message": content, "access_token": token}).encode()
    req = urllib.request.Request(
        f"https://graph.facebook.com/v22.0/{PAGE_ID}/feed",
        data=data, method="POST"
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    return resp.get("id")


def post_image(img_path, caption):
    """Post image with caption to page. Requires `requests` library."""
    import requests as req
    token = get_page_token()
    if not token:
        return None
    with open(img_path, "rb") as f:
        files = {"source": ("image.png", f, "image/png")}
        data = {"message": caption, "access_token": token}
        r = req.post(
            f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos",
            files=files, data=data, timeout=20
        )
    result = r.json()
    return result.get("id")


def pick_next_image():
    """FIFO rotation: post one image per day, cycle when exhausted."""
    posted = set()
    if os.path.exists(POSTED_FILE):
        with open(POSTED_FILE) as f:
            posted = set(json.load(f))
    images = sorted([f for f in os.listdir(IMG_DIR) if f.endswith((".png", ".jpg"))])
    available = [f for f in images if f not in posted]
    if not available:
        log("All images posted — resetting cycle.")
        posted = set()
        available = images
    choice = available[0]
    posted.add(choice)
    with open(POSTED_FILE, "w") as f:
        json.dump(list(posted), f)
    return os.path.join(IMG_DIR, choice)


def generate_content():
    """Generate today's post content. Customize this."""
    date_str = datetime.now().strftime("%B %d, %Y")
    news_items = ["Headline 1", "Headline 2", "Headline 3"]
    return f"""📊 MARKET SNAPSHOT — {date_str}

Daily update to start your trading day.

🔹 {news_items[0]}
🔹 {news_items[1]}
🔹 {news_items[2]}

💡 What are you watching today?

#Forex #Trading #Markets"""


def main():
    log("=" * 50)
    log(f"Auto Post — {POST_MODE} mode")

    if POST_MODE == "image":
        img_path = pick_next_image()
        caption = generate_content()
        post_id = post_image(img_path, caption)
    else:
        content = generate_content()
        post_id = post_text(content)

    if post_id:
        log(f"✅ Posted: {post_id}")
    else:
        log("❌ Failed")


if __name__ == "__main__":
    main()
