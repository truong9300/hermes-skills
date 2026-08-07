#!/usr/bin/env python3
"""Forex 4 Daily — Auto Post với ảnh chart crop sẵn + link Exness affiliate.
Copy lên VPS + crontab để chạy mỗi sáng."""
import json, os, requests, random
from datetime import datetime

USER_TOKEN = os.environ.get("FB_USER_TOKEN", "YOUR_USER_TOKEN_HERE")
PAGE_ID = "1814194718820421"  # Forex 4 Daily
LOG_FILE = os.path.expanduser("~/fb-image-post.log")
IMG_DIR = os.path.expanduser("~/tchannel_cropped")
EXNESS_LINK = "https://one.exnessonelink.com/a/spbavs5l?source=app"
POSTED_FILE = os.path.expanduser("~/posted_images.json")

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f: f.write(f"[{ts}] {msg}\n")
    print(f"[{ts}] {msg}")

def get_token():
    r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}", timeout=10)
    for p in r.json()['data']:
        if p['id'] == PAGE_ID: return p['access_token']
    return None

def post_image(img_path, pair="XAUUSD"):
    token = get_token()
    if not token: return None
    caption = f"📊 {pair} CHART ANALYSIS\n\nTrade with Exness — low spreads, fast execution.\n👉 {EXNESS_LINK}\n\n#{pair.replace('/','')} #Forex #Trading #Exness"
    with open(img_path, 'rb') as img_file:
        resp = requests.post(f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos",
            files={'source': ('chart.png', img_file, 'image/png')},
            data={'message': caption, 'access_token': token})
    return resp.json().get('id')

def main():
    log("=" * 50)
    posted = set(json.load(open(POSTED_FILE))) if os.path.exists(POSTED_FILE) else set()
    images = sorted([f for f in os.listdir(IMG_DIR) if f.endswith(('.png','.jpg'))])
    available = [f for f in images if f not in posted]
    if not available: posted.clear(); available = images
    choice = available[0]
    post_id = post_image(os.path.join(IMG_DIR, choice))
    if post_id:
        posted.add(choice)
        json.dump(list(posted), open(POSTED_FILE, "w"))
        log(f"✅ {choice} — {len(available)-1} images left")

if __name__ == "__main__":
    main()
