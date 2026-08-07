# Pexels Stock Video Downloader (Puppeteer)

Node.js script using `puppeteer-extra` + `puppeteer-extra-plugin-stealth` to download free stock videos from Pexels.

## Script
```javascript
const p = require('puppeteer-extra');
const Stealth = require('puppeteer-extra-plugin-stealth');
p.use(Stealth());
const fs = require('fs');
const https = require('https');

(async () => {
  const b = await p.launch({headless:'new', args:['--no-sandbox']});
  const page = await b.newPage();
  await page.goto('PEXELS_VIDEO_URL', {waitUntil:'domcontentloaded', timeout:20000});
  await new Promise(r => setTimeout(r, 4000));

  const dlUrl = await page.evaluate(() => {
    const btn = document.querySelector('a[download]');
    return btn ? btn.href : null;
  });

  if (dlUrl) {
    const file = fs.createWriteStream('/root/output.mp4');
    await new Promise((resolve) => {
      https.get(dlUrl.replace('http://','https://'), res => {
        if (res.statusCode >= 300 && res.statusCode < 400) {
          https.get(res.headers.location, r2 => { r2.pipe(file); r2.on('end', resolve); });
        } else { res.pipe(file); res.on('end', resolve); }
      });
    });
    console.log('Downloaded:', fs.statSync('/root/output.mp4').size);
  }
  await b.close();
})();
```

## Landscape finance videos (confirmed working)
- https://www.pexels.com/video/stock-market-data-graph-855564/ → 19s, 1920x1080
- https://www.pexels.com/video/a-person-counting-cash-6700265/ → 16s, 2160x3840 (vertical)
- https://www.pexels.com/video/a-business-man-looking-at-stock-data-in-a-tablet-5061375/ → single frame
- https://www.pexels.com/video/close-up-video-of-person-using-calculator-6863239/ → single frame
