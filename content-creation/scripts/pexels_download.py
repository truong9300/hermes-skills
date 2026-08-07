#!/usr/bin/env python3
# pexels_download.py — Free stock video downloader (Pexels API)
# Run: python3 pexels_download.py
# Needs: PEXELS_API_KEY env var (free at pexels.com/api)
import os, json, urllib.request, urllib.parse

API_KEY = os.getenv("PEXELS_API_KEY", "YOUR_KEY_HERE")
BASE = "https://api.pexels.com/videos/search"
OUT = os.path.dirname(os.path.abspath(__file__))

# Map video number -> list of search queries (2-4 clips each)
QUERIES = {
    "v2_aokigahara": ["aokigahara forest", "japanese forest", "mount fuji forest", "japan nature"],
    "v3_food":       ["japanese food", "sushi preparation", "ramen bowl", "japan cuisine"],
    "v4_zen":        ["japanese garden", "zen garden", "kyoto temple", "zen meditation"],
}

def search(query, per_page=10):
    url = f"{BASE}?query={urllib.parse.quote(query)}&per_page={per_page}"
    req = urllib.request.Request(url, headers={
        "Authorization": API_KEY,
        "User-Agent": "Mozilla/5.0 (compatible; PexelsDownloader/1.0)"
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def best_video(videos):
    best = None
    for v in videos:
        for f in v.get("video_files", []):
            if f.get("width", 0) >= 1280:
                if best is None or f.get("width", 0) > best.get("width", 0):
                    best = f
                    best["_id"] = v["id"]
                    best["_dur"] = v.get("duration", 0)
    return best

def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        with open(path, "wb") as f:
            f.write(r.read())

def main():
    for vname, queries in QUERIES.items():
        d = os.path.join(OUT, vname)
        os.makedirs(d, exist_ok=True)
        print(f"\n[v] {vname}")
        n = 0
        for q in queries:
            try:
                data = search(q, per_page=10)
                vs = data.get("videos", [])
                if not vs:
                    print(f"  ! no results: {q}"); continue
                b = best_video(vs)
                if not b:
                    print(f"  ! no HD clip: {q}"); continue
                fn = f"{vname}_{n:02d}_{b['_id']}.mp4"
                download(b["link"], os.path.join(d, fn))
                print(f"  + {fn} ({b['width']}x{b['height']}, {b['_dur']}s)")
                n += 1
            except Exception as e:
                print(f"  ! {q}: {e}")
        print(f"  -> {n} clips")

if __name__ == "__main__":
    main()
