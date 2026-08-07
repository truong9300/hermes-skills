# AI News Hot Monitor — RSS + Keyword Detection

## Pattern

Check RSS feeds every N minutes/hours. If a new article matches hot keywords, post it immediately to the Facebook page.

## Keywords That Trigger "Hot" Detection

```python
HOT_KEYWORDS = [
    "openai", "gpt-5", "chatgpt", "sam altman",
    "google", "gemini", "deepmind",
    "anthropic", "claude",
    "meta", "llama",
    "nvidia", "h100", "b200",
    "apple intelligence",
    "xai", "grok", "elon",
    "sora", "veo", "video generation",
    "agi", "superintelligence", "reasoning",
    "regulation", "ban", "lawsuit", "sue",
    "breakthrough", "milestone",
    "billion", "funding",
    "launch", "release", "announce",
    "deepseek", "qwen", "mistral",
]
```

## RSS Feeds

```python
RSS_FEEDS = [
    "https://feeds.feedburner.com/TechCrunch/",
    "https://venturebeat.com/feed/",
    "https://www.theverge.com/ai-artificial-intelligence/rss.xml",
]
```

## CRITICAL: Date Filtering (Skip Old Articles)

RSS feeds regularly return stale articles from 2022-2023 mixed with current content. **Always filter by pubDate** — without this, a "Top 10 AI Tools in 2023" article gets posted as breaking news:

```python
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone, timedelta

cutoff = datetime.now(timezone.utc) - timedelta(hours=48)
for item in root.iter("item"):
    pub_date_str = item.findtext("pubDate", "")
    if pub_date_str:
        try:
            pub_date = parsedate_to_datetime(pub_date_str)
            if pub_date < cutoff:
                continue  # Skip old articles
        except:
            pass  # Can't parse date, keep it
    # ... process item
```

The `email.utils.parsedate_to_datetime` function handles standard RSS date formats like `"Mon, 15 Jul 2026 12:00:00 GMT"`.

## Duplicate Detection

Track posted URLs in a local JSON file. Keep last 500 entries.

## Source Link as Comment

After posting to Facebook, comment on the post with the original source URL:

```python
post_id = result["id"]
if source_url:
    comment = f"Source: {source_url}"
    requests.post(f"https://graph.facebook.com/v22.0/{post_id}/comments",
        data={"message": comment, "access_token": page_token}, timeout=10)
```

## Cron Schedule

```bash
0 * * * * cd /home/opc && /home/opc/hermes-env/bin/python3 /home/opc/ai-hotnews.py >> /home/opc/ai-hotnews.log 2>&1
```

Always use full venv Python path in cron.

## HTML Stripping

RSS descriptions often contain raw HTML. Strip before posting:

```python
import re
desc = re.sub(r'<[^>]+>', ' ', desc)
desc = re.sub(r'\s+', ' ', desc).strip()
```

## Caption Format (Brand Consistency)

Use emoji based on detected keywords: 🔍 Google, 🍎 Apple, 💻 Microsoft, 🖥️ NVIDIA, 📘 Meta, ⚖️ Legal, 🤖 General AI.

## Zero Token Cost

Keyword matching uses NO LLM. Only RSS fetches + 1-2 Facebook API calls per post. Max 1 hot post per cron run.
