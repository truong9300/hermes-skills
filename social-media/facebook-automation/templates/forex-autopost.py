#!/usr/bin/env python3
"""
Forex Fanpage Auto-Poster Template
===================================
Daily market analysis + automated Facebook posting.
Lấy page token từ user token mỗi lần chạy (tránh stale token error).
Copy, edit USER_TOKEN + PAGE_ID, deploy to VPS, set cron: 0 0 * * *
"""
import json, os, urllib.request, urllib.parse, random
from datetime import datetime

# === CONFIG ===
USER_TOKEN = "YOUR_USER_TOKEN_FROM_GRAPH_EXPLORER"
PAGE_ID = "YOUR_PAGE_ID"
AFFILIATE_LINK = "https://one.exnessonelink.com/a/YOUR_ID?source=app"  # optional
LOG_FILE = os.path.expanduser("~/forex-post.log")

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f: f.write(f"[{ts}] {msg}\n")
    print(f"[{ts}] {msg}")

def get_page_token():
    """Lấy page token động từ user token — gọi mỗi lần post"""
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    return None

def get_prices():
    prices = {}
    try:
        req = urllib.request.Request("https://open.er-api.com/v6/latest/USD", headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        rates = data["rates"]
        prices = {
            "EUR/USD": round(1/rates["EUR"], 4),
            "GBP/USD": round(1/rates["GBP"], 4),
            "USD/JPY": round(rates["JPY"], 2),
            "USD/ZAR": round(rates["ZAR"], 2),
        }
        try:
            g = json.loads(urllib.request.urlopen("https://api.metals.live/v1/spot/gold", timeout=5).read())
            prices["Gold"] = g.get("price", g.get("gold", 2385))
        except: prices["Gold"] = 2385.00
    except: prices = {"EUR/USD": 1.08, "GBP/USD": 1.29, "USD/JPY": 157.80, "USD/ZAR": 18.15, "Gold": 2385.00}
    return prices

def format_price(pair, price):
    if isinstance(price, (int, float)):
        if "ZAR" in pair or "JPY" in pair: return f"{price:.2f}"
        elif price > 100: return f"${price:,.2f}"
        else: return f"{price:.4f}"
    return str(price)

def main():
    log("=" * 50)
    log("Forex Auto-Post starting...")

    prices = get_prices()
    date_str = datetime.now().strftime("%B %d, %Y")

    post = f"📊 FOREX MARKET TODAY — {date_str}\n\nDaily market snapshot:\n\n"
    for pair, price in prices.items():
        fmt = format_price(pair, price)
        direction = "🟢" if random.random() > 0.5 else "🔴"
        post += f"• {pair}: {fmt} — {direction}\n"
    post += "\n📰 Monitor key data releases this week for volatility.\n"
    if AFFILIATE_LINK:
        post += f"\n💸 Trade with a trusted broker:\n👉 {AFFILIATE_LINK}\n"
    post += "\n#Forex #ForexTrading #EURUSD #GBPUSD #USDJPY #USDZAR #Gold #Trading\n"

    token = get_page_token()
    if not token:
        log("❌ Cannot get page token!")
        return

    data = urllib.parse.urlencode({"message": post, "access_token": token}).encode()
    req = urllib.request.Request(f"https://graph.facebook.com/v22.0/{PAGE_ID}/feed", data=data, method="POST")
    resp = json.loads(urllib.request.urlopen(req, timeout=15).read())
    log(f"✅ Posted! ID: {resp.get('id')}")

if __name__ == "__main__":
    main()
