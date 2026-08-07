# Vietnamese Government Data Sources

Public databases accessible for scraping (no auth, no API key needed):

## 1. Cổng Thông tin Chính sách Quân đội
- **URL:** `http://chinhsachquandoi.gov.vn/liet-si.htm`
- **Data:** Danh sách liệt sỹ Việt Nam
- **Format:** HTML table with pagination (`?p=N`)
- **Total pages:** ~16,477 (as of 2026)
- **Records per page:** 10
- **Row fields:** Họ tên, Năm sinh, Quê quán, Ngày hy sinh, Nơi hy sinh, Nơi an táng
- **Detail links:** `/chi-tiet-liet-si.htm?id=N`
- **Notes:** No CAPTCHA, no rate limiting observed. Server responds in ~1.6s on average.

## 2. thongtinlietsi.gov.vn
- Official government portal (Ministry of Labor, War Invalids and Social Affairs)
- Has search functionality by name, hometown, year
- May have anti-scraping measures

---

## Efficient Large-Scale Scraping

For scraping thousands of pages efficiently, use concurrent requests with sampling.

### Strategy: Sample Every Nth Page

Scraping all 16,477 pages would take hours. Instead, sample every 3rd-5th page across the range for geographic diversity — the data is sorted geographically not alphabetically, so sampling across the page range gives diverse coverage.

### Concurrent Scraping (Recommended)

```python
import requests, json, re, time
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "http://chinhsachquandoi.gov.vn/liet-si.htm"
OUTPUT = "src/data/martyrs.json"

def parse_page(html):
    soup = BeautifulSoup(html, 'html.parser')
    table = soup.find('table')
    if not table: return []
    rows = table.find_all('tr')[1:]
    martyrs = []
    for row in rows:
        cols = row.find_all('td')
        if len(cols) < 7: continue
        name_link = cols[1].find('a')
        name = name_link.get_text(strip=True) if name_link else cols[1].get_text(strip=True)
        detail_id = None
        if name_link and name_link.get('href'):
            m = re.search(r'id=(\d+)', name_link['href'])
            if m: detail_id = m.group(1)
        martyrs.append({
            'id': detail_id,
            'ho_ten': name,
            'nam_sinh': cols[2].get_text(strip=True),
            'que_quan': cols[3].get_text(strip=True),
            'ngay_hy_sinh': cols[4].get_text(strip=True),
            'noi_hy_sinh': cols[5].get_text(strip=True),
            'noi_an_tang': cols[6].get_text(strip=True),
        })
    return martyrs

def fetch_page(page_num):
    url = f"{BASE_URL}?p={page_num}&timkiem=&hoten=&quequan=&noihysinh=&noiantang=&namsinh=&ngayhysinh=&thanghysinh=&namhysinh="
    try:
        resp = requests.get(url, timeout=30)
        resp.encoding = 'utf-8'
        return page_num, parse_page(resp.text), None
    except Exception as e:
        return page_num, [], str(e)

# Configuration
step = 3          # every 3rd page
max_page = 5000   # up to page 5000
pages = list(range(1, max_page + 1, step))
all_martyrs = []
max_workers = 5   # 5 concurrent workers — higher values may cause timeouts

# Batch processing (save incrementally)
batch_size = 250
batches = [pages[i:i+batch_size] for i in range(0, len(pages), batch_size)]

for batch_idx, batch in enumerate(batches):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_page, p): p for p in batch}
        for future in as_completed(futures):
            page, martyrs, err = future.result()
            all_martyrs.extend(martyrs)
    
    # Save after each batch so progress isn't lost on timeout
    with open(OUTPUT, 'w', encoding='utf-8') as f:
        json.dump({
            'total': len(all_martyrs),
            'source': BASE_URL,
            'pages_scraped': len(all_martyrs) // 10,
            'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'martyrs': all_martyrs,
        }, f, ensure_ascii=False, indent=2)
    
    print(f"Batch {batch_idx+1}/{len(batches)}: {len(all_martyrs)} total records")
    time.sleep(0.5)  # pause between batches
```

### Running from Android Termux

On Termux, the full scrape can take 10-20 minutes. Use background process:

```bash
# Start in background with notification when done
cd /path/to/project
python3 -u scrape.py
# Or via Hermes terminal tool:
# terminal(command="python3 -u scrape.py", background=True, notify_on_complete=True)
```

### Pitfalls on Termux

| Problem | Cause | Fix |
|---------|-------|-----|
| `soup.find(text=...)` deprecated | BS4 4.15+ renamed `text`→`string` | Use `soup.find(string=...)` |
| Script produces no output for minutes | Print buffering | Add `-u` flag: `python3 -u script.py` |
| Concurrent requests fail | Termux network stack with many concurrent connections | Reduce `max_workers` to 3-5 |
| Scrape times out after 10 min | Hermes terminal default 600s timeout | Use `background=True, notify_on_complete=True` for long scrapes |

## Older Sequential Pattern (Deprecated for Large Jobs)

Only use for <500 pages. For larger jobs, use the concurrent pattern above.
