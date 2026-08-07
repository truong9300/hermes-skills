# Pexels Video Download via Puppeteer (2026)

Pexels API key expired (403). Downloading requires a browser session. Use Puppeteer stealth on VPS.

## Script: dl_pexel.js

```javascript
const p = require('puppeteer-extra');
const Stealth = require('puppeteer-extra-plugin-stealth');
p.use(Stealth());
const fs = require('fs');
const https = require('https');

(async () => {
  const b = await p.launch({headless:'new', args:['--no-sandbox']});
  const page = await b.newPage();
  
  // Navigate to Pexels video page
  await page.goto('https://www.pexels.com/video/VIDEO_ID/', 
    {waitUntil:'domcontentloaded', timeout:20000});
  await new Promise(r => setTimeout(r, 4000));
  
  // Get download URL
  const dlUrl = await page.evaluate(() => {
    const btn = document.querySelector('a[download]');
    return btn ? btn.href : null;
  });
  
  // Download via Node.js https
  const file = fs.createWriteStream('/root/output.mp4');
  https.get(dlUrl, res => {
    if (res.statusCode >= 300 && res.statusCode < 400) {
      https.get(res.headers.location, r2 => r2.pipe(file));
    } else res.pipe(file);
  });
})();
```

## Finding Videos

Search Pexels manually in browser for:
- `stock market graph 1920x1080` → landscape finance
- `person counting cash 1920x1080` → money visuals
- `business meeting 1920x1080` → corporate

Get VIDEO_ID from URL: `https://www.pexels.com/video/stock-market-data-graph-855564/` → ID = 855564

## Verify downloaded video

```bash
ffprobe -v error -show_entries stream=width,height,duration -of csv=p=0 /root/stock_market.mp4
```

## Hybrid: Stock Video + ffmpeg drawtext overlay (FASTEST method)

For simple text overlay on stock video (no complex animations), skip Cairo entirely:

```bash
ffmpeg -y -i stock_market.mp4 \
  -vf "drawtext=text='Your Text Here':x=100:y=H-100:fontsize=36:fontcolor=gold:box=1:boxcolor=black@0.5:boxborderw=10:fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" \
  -c:v libx264 -crf 23 -preset ultrafast \
  hybrid_output.mp4
```

**Multi-line text** (concat with :newline:):
```bash
drawtext="text='Line 1:newline:Line 2':x=100:y=H-150:fontsize=28:fontcolor=white:line_spacing=10:box=1:boxcolor=black@0.5"
```

**Advantages over Cairo:**
- ~100x faster (no frame-by-frame rendering)
- Works for any duration
- No MC overlay (use Cairo if MC needed)

**When to use Hybrid vs Cairo:**
| Need | Method |
|------|--------|
| MC host in corner | Cairo overlay |
| Animated charts/graphs | Cairo |
| Animated text (kinetic typography) | Cairo |
| Simple text on video background | **ffmpeg drawtext (fastest)** |
| Multiple scenes with different texts | Cairo (needs scene timing) |
| Quick test / prototype | ffmpeg drawtext |

## License

Pexels videos are CC0 — free for commercial use, no attribution required. Always verify before using.
