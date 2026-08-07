#!/usr/bin/env python3
"""
AI News Daily — Auto-Poster Template
=====================================
Daily AI news roundup + automated Facebook posting via Graph API.
Động: lấy page token từ user token mỗi lần chạy.

Copy, edit config, deploy to VPS, set cron: 0 13 * * * python3 ainews-autopost.py
"""
import json, os, urllib.request, urllib.parse, random
from datetime import datetime
from xml.etree import ElementTree

# === CONFIG ===
USER_TOKEN = "YOUR_USER_TOKEN"  # thay = token từ Graph API Explorer
PAGE_ID = "YOUR_PAGE_ID"        # ID page muốn đăng
PAGE_NAME = "AI News Daily"
LOG_FILE = os.path.expanduser("~/ainews-post.log")

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f: f.write(f"[{ts}] {msg}\n")
    print(f"[{ts}] {msg}")

def get_page_token():
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None

def get_ai_news():
    news = []
    sources = [
        "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
        "https://feeds.feedburner.com/TechCrunch/",
        "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
    ]
    for url in sources:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            tree = ElementTree.parse(urllib.request.urlopen(req, timeout=10))
            for item in tree.findall(".//item")[:3]:
                title = item.findtext("title", "")
                if any(w in title.lower() for w in ["ai", "artificial", "machine", "gpt", "llm", "openai", "google", "meta", "microsoft", "nvidia"]):
                    news.append(title)
        except: pass
    if not news:
        news = ["OpenAI announces new reasoning model", "Nvidia unveils next-gen AI chip", "Google DeepMind breakthrough"]
    return list(dict.fromkeys(news))[:5]

def main():
    log("=" * 50)
    log(f"{PAGE_NAME} — Auto Post")

    news = get_ai_news()
    for n in news:
        log(f"  • {n[:60]}...")

    topic = random.choice(["🤖 AI Breakthroughs", "🧠 ML News", "⚡ AI Hardware", "🔬 Research"])
    date_str = datetime.now().strftime("%B %d, %Y")

    content = f"🤖 AI NEWS DIGEST — {date_str}\n\n{topic}\n\n"
    for i, item in enumerate(news, 1):
        content += f"{i}. {item}\n\n"
    content += """Which story caught your eye? 👇\n\n#AI #ArtificialIntelligence #TechNews #MachineLearning #OpenAI #NVIDIA\n"""

    log("Posting...")
    token = get_page_token()
    if not token:
        log("❌ Cannot get page token!")
        return
    data = urllib.parse.urlencode({"message": content, "access_token": token}).encode()
    req = urllib.request.Request(f"https://graph.facebook.com/v22.0/{PAGE_ID}/feed", data=data, method="POST")
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    log(f"✅ Posted! ID: {resp.get('id')}")

if __name__ == "__main__":
    main()
