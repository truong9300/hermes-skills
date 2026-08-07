---
name: facebook-page-automation
description: Automate Facebook Page (fanpage) management via Graph API — post content, check monetization, manage multiple pages.
version: 1.0.0
author: Hermes Agent
metadata:
  hermes:
    tags: [facebook, graph-api, fanpage, social-media, automation, api]
---

# Facebook Page Automation (Graph API)

Điều khiển Facebook fanpage tự động qua Graph API. Phù hợp với:
- Các page content tự động (forex, tin tức, AI...)
- Quản lý nhiều fanpage cùng lúc
- Auto-post theo lịch

## 1. App Setup

Tạo/ dùng app Facebook Developer:

1. Vào [developers.facebook.com/apps](https://developers.facebook.com/apps)
2. Tạo app → **Business** (hoặc dùng app có sẵn)
3. **Use Cases** → **Pages API** → **Add** các quyền:
   - `pages_read_engagement` — đọc tương tác
   - `pages_manage_posts` — đăng bài (bắt buộc)
   - `pages_show_list` — xem các page

## 2. Lấy Token

### User Token (lâu dài hơn, dùng làm "master key")
```python
Graph API Explorer → chọn app → chọn permissions → Generate Access Token
```

### 🔑 Page Token — LẤY ĐỘNG MỖI LẦN (tránh stale token error)

⚠️ **Page token bị HTTP 400 "could not be decrypted" nếu lưu cứng trong script** — lỗi stale token phổ biến. Luôn lấy từ user token tại runtime:

```python
import urllib.request, json

USER_TOKEN = "EAA..."  # user token — source of truth

def get_page_token(page_id):
    url = f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    for p in data.get("data", []):
        if p["id"] == page_id:
            return p["access_token"]
    return None
```

### Lấy Page Token cho một page cụ thể (khi có nhiều page)

```python
r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={USER_TOKEN}")
for p in r.json()["data"]:
    if "forex" in p["name"].lower():
        PAGE_TOKEN = p["access_token"]
        PAGE_ID = p["id"]
        break
```

### Kiểm tra permissions
```python
r = requests.get(f"https://graph.facebook.com/v22.0/me/permissions?access_token={token}")
for p in r.json()["data"]:
    print(f"{p['permission']}: {p['status']}")
```

## 3. Đăng bài

### Text post
```python
data = {"message": "Content here", "access_token": PAGE_TOKEN}
r = requests.post(f"https://graph.facebook.com/v22.0/{PAGE_ID}/feed", data=data)
# Response: {"id": "pageid_postid"}
```
### Image post (local file upload)

```python
import requests

with open("/path/to/chart.png", "rb") as f:
    files = {"source": ("chart.png", f, "image/png")}
    data = {"message": "Caption here", "access_token": PAGE_TOKEN}
    r = requests.post(f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos", files=files, data=data)
# Response: {"id": "pageid_postid"}
```

⚠️ **Lưu ý:** không dùng `data=` và `files=` cùng lúc với biến trùng tên `r` — gây lỗi "Streamed bodies and files are mutually exclusive". Đặt tên biến khác nhau (`post_data`, `resp`, v.v.).

### Video post
```python
# Large files use upload protocol
requests.post(f"https://graph.facebook.com/v22.0/{PAGE_ID}/videos",
    data={"title": "...", "description": "...", "access_token": PAGE_TOKEN},
    files={"source": open("video.mp4", "rb")})
```

## 4. Xử lý lỗi thường gặp

| Lỗi | Nguyên nhân | Fix |
|-----|------------|-----|
| `(#200) requires pages_manage_posts` | Token thiếu quyền | Vào App → Use Cases → Pages API → thêm pages_manage_posts |
| `(#200) requires app being installed` | App chưa được cài | Vào Graph API Explorer → cấp quyền page lại |
| HTTP 400 "access token could not be decrypted" | **Stale page token** — lưu cứng quá lâu | Sửa code lấy page token động từ user token mỗi lần (xem mục 2) |
| `(#100) param message is required` | Thiếu nội dung | Thêm `message=` vào POST data |
| `(#3) Application does not have the capability` | App chưa có feature "Page Management" | Không fix được qua API — làm thủ công trên browser |
| `(#152) Invalid Page Category` | Sai mã danh mục khi tạo page | Không tạo page qua API được — tạo thủ công trên browser |
| `(#200) Provide valid app ID` | Gọi API public không có token | Luôn dùng access_token |

## 4.1. Image Crop Workflow (Telegram → Facebook)

Khi lấy ảnh chart từ Telegram channel (vd: TCHANNEL t.me/tchannelt68) và đăng lên fanpage:

### Capture từ Telegram bằng Chromium + Xvfb

```python
options.add_argument("--single-process")  # REQUIRED on Termux Android
driver.get(f"https://t.me/{channel}/{post_id}")
time.sleep(3)
driver.save_screenshot(f"post_{post_id}.png")
```

### Crop UI thừa

```python
from PIL import Image

img = Image.open("post_4504.png")
w, h = img.size
# Giá trị crop chính xác cho MT4 app trên Android:
# Top: 138px (xóa BID/ASK toolbar + H1 timeframe selector)
# Bottom: 205px (xóa nav menu + Android nav buttons)
# Sides: 5px (xóa viền)
cropped = img.crop((5, 138, w - 5, h - 205))
cropped.save("clean_chart.png")
```

Crop values cần điều chỉnh theo thiết bị. Luôn kiểm tra ảnh sau crop bằng `vision_analyze()`. Nếu chart bị méo, điều chỉnh dần từng 5px.

### Post lên Facebook

```python
with open("clean_chart.png", "rb") as img_file:
    resp = requests.post(
        f"https://graph.facebook.com/v22.0/{PAGE_ID}/photos",
        files={"source": ("chart.png", img_file, "image/png")},
        data={"message": caption, "access_token": PAGE_TOKEN})
```

⚠️ **Không đặt biến trùng tên** — xem mục 4.2.

## 4.2. requests.post — Lỗi "Streamed bodies and files are mutually exclusive"

Khi dùng `requests.post` với cả `files=` và `data=`, tránh đặt biến response trùng tên với biến file:

```python
# ❌ SAI: r được dùng cho cả response và file reader
with open("chart.png", "rb") as r:
    r = requests.post(url, files={"source": r}, data={"message": "..."})  # Lỗi!

# ✅ ĐÚNG: đặt tên khác nhau
with open("chart.png", "rb") as img_file:
    resp = requests.post(url, files={"source": img_file}, data={"message": "..."})
```

Lỗi xảy ra vì `r` là generator bên trong `with`, nhưng cũng gán cho response → Python không phân biệt được.

## 4.5. Personal Timeline Posting — KHÔNG THỂ TỰ ĐỘNG

⚠️ **Facebook không cho phép đăng bài lên timeline cá nhân qua automation.**

Đã thử tất cả các phương pháp, đều thất bại:

| Phương pháp | Kết quả | Lý do |
|------------|---------|-------|
| **Graph API** `/me/feed` | ❌ Lỗi (#200) | Cần `publish_to_actions` — Facebook ngừng cấp cho app mới từ 2023 |
| **Selenium Chromium** trên Facebook.com | ❌ Crash | Trang web quá nặng, renderer crash trên Termux Android |
| **Selenium** mbasic / touch.facebook.com | ❌ Redirect | Redirect về www rồi crash |
| **curl + mbasic** | ❌ Blocked | Facebook chặn bot trả về unsupported interstitial |

**Giải pháp duy nhất:** Đăng thủ công từ app Facebook. Hoặc dùng tính năng **Share bài từ fanpage** lên timeline cá nhân.

## 5. Page — Shadow Ban & Visibility (API Posts Hidden)

**Triệu chứng:** Bài đăng qua API chỉ admin thấy, người khác vào trang không thấy bài nào.
API trả về `{"id": "..."}` nhưng post không hiển thị với ai ngoài admin/followers.
**Lưu ý:** Vấn đề này xảy ra trên CẢ page cũ có 3K+ followers (đã test thực tế tháng 7/2026) — không phải chỉ page mới. Facebook New Pages Experience mặc định hạn chế reach của API posts với người lạ (non-followers + non-friends) bất kể page có bao nhiêu like. Page 3K followers + 26 talking_about vẫn bị ẩn API posts với người không follow — không tương quan với độ tuổi/kích cỡ page.\n\n**Các bài đăng thủ công (copy-paste từ app Facebook) thì hiển thị bình thường với bạn bè.** Đã test: thủ công = visible, API = hidden — trên cùng page, cùng nội dung, cùng thời điểm.

**Nguyên nhân:**
- Facebook New Pages Experience tự động chôn bài đăng qua API, đặc biệt page có link affiliate hoặc category nhạy cảm
- **Page category sai → bị giới hạn reach rất nặng.** Nếu page AI/Tech để category "Dịch vụ tài chính" (Financial Services) — category bị kiểm soát chặt, posts hầu như không hiển thị với non-followers

**Cách kiểm tra category:**
```bash
GET /v22.0/{page_id}?fields=id,name,category&access_token={token}
# Nếu thấy "Dịch vụ tài chính" / "Financial Services" — cần đổi ngay
```

**Cách sửa category (thủ công — không có API):**
1. Vào Facebook app → page → **Settings** → **Edit Page Info**
2. Kéo xuống **Category** → chọn đúng: "Khoa học & Công nghệ" (AI news), "Tin tức & Truyền thông" (news)
3. Lưu lại

**Cách xử lý thêm:**
1. **Đăng thủ công từ app Facebook** 2-3 bài đầu (text + ảnh, KHÔNG link affiliate)
2. **Tương tác với page khác** — like, comment để page có hoạt động tự nhiên
3. **Bỏ link affiliate khỏi bài đăng** — để link trong bio/page info thay vì trong post
4. **Sau 1-2 tuần** khi page đã ổn, mới bật lại auto post API
5. **Photo posts > Text posts** — bài ảnh + caption qua `/{page_id}/photos` endpoint thường hiển thị tốt hơn text-only. Dùng URL-based upload không cần file:
   ```python
   requests.post(f"https://graph.facebook.com/v22.0/{page_id}/photos",
       data={"url": img_url, "message": "Caption", "access_token": page_token})
   ```
6. **Screenshot posts** — nếu dùng ảnh AI generate, Facebook gắn label "AI generated" và giảm reach. Giải pháp: chụp screenshot web báo thật (Google News) rồi đăng ảnh đó. Xem Section 11.

## 6. Đổi tên Page

**Qua API:** Cần quyền `pages_manage_metadata` + App phải có feature **"Page Management"** được Facebook phê duyệt. Thường thất bại với lỗi `(#3) Application does not have the capability`. Cách duy nhất là đổi thủ công qua browser.

**Qua browser:**
1. Vào Facebook → mở page → **Edit Page** → **Settings** → **Page Info**
2. Sửa dòng **Name** → **Save Changes**

## 7. Auto-post theo lịch (Cron)

### Setup trên VPS

```bash
# Copy script lên VPS
scp script.py user@vps:~/script.py

# Thêm cron job (VPS thường UTC, Vietnam = UTC+7)
# 0:00 UTC = 7:00 Vietnam (forex), 13:00 UTC = 20:00 Vietnam (AI news)
ssh user@vps "
(crontab -l 2>/dev/null; echo '0 0 * * * cd /home/user && python3 ~/script.py >> ~/post.log 2>&1') | crontab -
"
```

### Cron management từ Termux Hermes

```bash
# Tạo cron job
hermes cron create \\
  --name "Forex Auto-Post" \\
  --schedule "0 0 * * *" \\
  --script "python3 /home/user/forex-autopost.py" \\
  --no-agent true

# Xem cron
hermes cron list

# Xóa cron
hermes cron remove JOB_ID
```

## 8. Token hết hạn

**Dấu hiệu:** `/me/accounts` trả về lỗi auth hoặc danh sách rỗng.

**Cách xử lý:**
1. Vào [developers.facebook.com/tools/access_token](https://developers.facebook.com/tools/access_token/)
2. Generate lại User Token
3. Thay token mới vào script

## 8.5. Facebook New Pages Experience — API Limitations

As of 2025-2026, Facebook is migrating pages to the **"New Pages Experience"**. This breaks several Graph API endpoints that older skills may reference:

| Endpoint | Status | Error |
|----------|--------|-------|
| `search?q=...&type=page` | ❌ | `Permissions error` — subcode 2069030 |
| `/{page_id}/likes` | ❌ | `Permissions error` — subcode 2069033 |
| `/{page_id}/feed` POST | ✅ | Still works |
| `/{post_id}/comments` POST (own posts) | ✅ | Works — tested successfully |
| `/{post_id}/comments` POST (other pages) | ❌ | Blocked for most — page must have existing relationship |
| Groups (as page) | ❌ | **Pages cannot join groups.** Only user profiles can be group members |

**Summary:** With the New Pages Experience, automated cross-page engagement is no longer possible via API. Pages can only:
- ✅ Post to their own timeline
- ✅ Comment/reply on their own posts
- ✅ Send messages (Page Messaging API)
- ❌ Like/follow other pages
- ❌ Search for pages
- ❌ Join groups
- ❌ Comment on other pages' posts (mostly)

### Workaround for Cross-Page Engagement

Use **Selenium browser automation** to log in as the user and interact manually:
- Requires a full desktop browser environment (VPS with GPU or Windows VPS with RDP)
- Playwright or Selenium with Chrome/Chromium
- Login as personal profile, navigate to target page, then switch to "Page view" to interact

## 8.6. User Has No Groups

If `GET /me/groups` returns `{"data": []}`, the user is not a member of any Facebook groups. Page-based group automation cannot work — the page itself cannot join groups, and the personal profile must be a group member first.

## 8.7. Page Interaction Capability Matrix

A quick reference of what `pages_manage_posts` + `pages_manage_engagement` + `pages_read_engagement` tokens can do:

| Action | API Endpoint | Works? |
|--------|-------------|--------|
| Post to own page | `POST /{page_id}/feed` | ✅ |
| Post image to own page | `POST /{page_id}/photos` | ✅ |
| Comment on own post | `POST /{post_id}/comments` | ✅ |
| Reply to comment | `POST /{comment_id}/comments` | ✅ |
| Read own posts | `GET /{page_id}/posts` | ✅ |
| Like own post | `POST /{post_id}/likes` | ✅ (as page) |
| Comment on other page | `POST /{other_post_id}/comments` | ❌ (New Pages blocks) |
| Search pages | `GET /search?q=...&type=page` | ❌ (subcode 2069030) |
| List user groups | `GET /me/groups` | ✅ (empty = no groups) |
| Like other page | `POST /{page_id}/likes` | ❌ (subcode 2069033) |
| Follow another page | `POST /{page_id}/subscribedto` | ❌ (subcode 2069033) |

## 8.8. Hot News Monitoring (RSS → Auto-Post)

Pattern for AI/tech news pages: fetch RSS feeds periodically, detect breaking news via keyword matching, post immediately — **zero LLM/AI cost**.

### Architecture

```
Cron (hourly on VPS)
  → RSS feeds (TechCrunch, VentureBeat, The Verge, NYT)
  → Keyword matching (no AI calls)
  → Strip HTML from descriptions
  → Post to Facebook if news is "hot" + not already posted
  → State file (JSON) tracks posted URLs → no duplicates
```

### Core Functions

```python
import re, requests, urllib.request, json, html
from xml.etree import ElementTree

RSS_FEEDS = [
    "https://feeds.feedburner.com/TechCrunch/",
    "https://venturebeat.com/feed/",
    "https://www.theverge.com/ai-artificial-intelligence/rss.xml",
    "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
]

HOT_KEYWORDS = [
    "openai", "chatgpt", "sam altman", "google", "gemini",
    "anthropic", "claude", "meta", "llama", "nvidia",
    "breakthrough", "lawsuit", "launch", "record",
    "deepseek", "mistral", "funding", "billion",
]

def fetch_rss(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    resp = urllib.request.urlopen(req, timeout=15)
    tree = ElementTree.parse(resp)
    return [{"title": html.unescape(i.findtext("title","")),
             "link": i.findtext("link",""),
             "desc": html.unescape(i.findtext("description",""))}
            for i in tree.iter("item")]

def is_hot(title, desc):
    text = (title + " " + desc).lower()
    matches = [kw for kw in HOT_KEYWORDS if kw in text]
    return len(matches) >= 1 and len(text.split()) >= 60

def strip_html(text):
    """Remove HTML tags from RSS description before posting"""
    text = re.sub(r'<[^>]+>', ' ', text)  # strip tags
    text = re.sub(r'\s+', ' ', text).strip()  # normalize whitespace
    return text[:500]

def get_page_token(page_id, user_token):
    r = requests.get(f"https://graph.facebook.com/v22.0/me/accounts?access_token={user_token}", timeout=10)
    for p in r.json().get("data", []):
        if p["id"] == page_id:
            return p["access_token"]
    return None
```python
def post_to_page(page_id, caption, user_token, source_url=""):
    token = get_page_token(page_id, user_token)
    r = requests.post(f"https://graph.facebook.com/v22.0/{page_id}/feed",
                      data={"message": caption, "access_token": token}, timeout=15)
    result = r.json()
    if "id" in result:
        post_id = result["id"]
        # Comment source link on the post
        if source_url:
            comment = f"Source: {source_url}"
            requests.post(f"https://graph.facebook.com/v22.0/{post_id}/comments",
                data={"message": comment, "access_token": token}, timeout=10)
        return True
    return False
```

### Date Filtering (CRITICAL — Skip Old Articles)

RSS feeds regularly return stale articles from 2022-2023 mixed with current content. **Always filter by pubDate** — skip articles older than 48h:

```python
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone, timedelta

def fetch_rss(url, max_age_hours=48):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    resp = urllib.request.urlopen(req, timeout=15)
    tree = ElementTree.parse(resp)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    items = []
    for item in tree.iter("item"):
        pub_date_str = item.findtext("pubDate", "")
        if pub_date_str:
            try:
                pub_date = parsedate_to_datetime(pub_date_str)
                if pub_date < cutoff:
                    continue  # Skip old articles
            except:
                pass  # Can't parse date, keep it
        items.append({
            "title": html.unescape(item.findtext("title","")),
            "link": item.findtext("link",""),
            "desc": html.unescape(item.findtext("description",""))
        })
    return items
```

```python
STATE_FILE = "~/ai-news-state.json"

def load_state():
    try:
        with open(os.path.expanduser(STATE_FILE)) as f: return json.load(f)
    except: return {"posted_urls": [], "posted_titles": []}

def save_state(state):
    # Keep last 500 to bound file size
    state["posted_urls"] = state["posted_urls"][-500:]
    state["posted_titles"] = state["posted_titles"][-500:]
    with open(os.path.expanduser(STATE_FILE), "w") as f: json.dump(state, f)
```

### Caption Format (Matches Daily Digest Style)

The hot news caption should match the page's daily digest format for brand consistency. Use emoji selection based on detected keywords:

```python
from datetime import datetime

def generate_caption(title, desc):
    desc = strip_html(desc)
    if desc.endswith("\u2026") or desc.endswith("..."):
        desc = desc[:-3]
    
    date_str = datetime.now().strftime("%B %d, %Y")
    
    # Pick emoji based on keywords in title+desc
    emoji = "\U0001f916"  # default robot
    text_lower = (title + " " + desc).lower()
    if any(k in text_lower for k in ["lawsuit", "sue", "ban", "regulation"]):
        emoji = "\u2696\ufe0f"  # scale (legal)
    elif any(k in text_lower for k in ["apple"]):
        emoji = "\U0001f34e"  # apple
    elif any(k in text_lower for k in ["microsoft", "copilot"]):
        emoji = "\U0001f4bb"  # laptop
    elif any(k in text_lower for k in ["nvidia"]):
        emoji = "\U0001f5a5\ufe0f"  # desktop
    elif any(k in text_lower for k in ["meta", "llama"]):
        emoji = "\U0001f4d8"  # book
    elif any(k in text_lower for k in ["google", "gemini", "deepmind"]):
        emoji = "\U0001f50d"  # magnifying glass
    elif any(k in text_lower for k in ["openai", "chatgpt", "gpt", "sam altman"]):
        emoji = "\U0001f916"  # robot
    
    caption = f"{emoji} HOT NEWS \u2014 {date_str}\n\n"
    caption += f"\U0001f525 {title}\n\n"
    caption += f"{desc}\n\n"
    caption += "\U0001f4a1 Why it matters: AI is reshaping every industry \u2014 staying informed gives you the edge.\n\n"
    caption += "#AI #ArtificialIntelligence #TechNews #MachineLearning #OpenAI"
    return caption.strip()
```

### State File (Duplicate Prevention)

```python
STATE_FILE = "~/ai-news-state.json"

def load_state():
    try:
        with open(os.path.expanduser(STATE_FILE)) as f: return json.load(f)
    except: return {"posted_urls": [], "posted_titles": []}

def save_state(state):
    # Keep last 500 to bound file size
    state["posted_urls"] = state["posted_urls"][-500:]
    state["posted_titles"] = state["posted_titles"][-500:]
    with open(os.path.expanduser(STATE_FILE), "w") as f: json.dump(state, f)
```

### Pitfalls (Hot News)

- **HTML in RSS descriptions:** RSS feeds often include `<div>`, `<a>`, `<img>` tags. **Always strip HTML** before posting — raw tags show up on Facebook and look broken.
- **Old articles in RSS feeds:** RSS feeds regularly return stale articles from 2022-2023 mixed with current content. **Always filter by pubDate** — skip articles older than 48h using `email.utils.parsedate_to_datetime()`. Without this filter, "top 10 AI tools in 2023" articles get posted as fresh news.
- **Caption format should match page style:** If the daily digest uses a specific format (emoji + date, hashtags, etc.), the hot news should use the same for brand consistency.
- **Zero token cost:** keyword matching uses NO LLM. Only RSS fetches (a few KB) + 1-2 Facebook API calls per post.
- **Rate limiting:** Max 1 hot post per cron run. The daily scheduled post (e.g., 13:00 UTC) handles general coverage.
- **State file path:** Use `os.path.expanduser("~/file.json")` — survives reboots. Keep it on the VPS, not a temp directory.
- **Cron Python PATH:** Cron runs with minimal `$PATH`. Always use full venv Python path:
  ```bash
  0 * * * * cd /home/opc && /home/opc/hermes-env/bin/python3 /home/opc/hotnews.py >> /home/opc/hotnews.log 2>&1
  ```

## 8.9. Telegram Channel Image Pipeline

When reposting chart images from Telegram signal channels (e.g., TCHANNEL) to Facebook fanpage:

### Method 1: Web Scraping (no Telegram account needed)

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument("--single-process")  # REQUIRED on Termux Android
options.add_argument("--no-sandbox")
options.binary_location = "/data/data/com.termux/files/usr/lib/chromium/chrome"

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service("/data/data/com.termux/files/usr/bin/chromedriver"),
    options=options
)

# Each public post has a page at t.me/channel/POST_ID
driver.get(f"https://t.me/tchannelt68/4504")
time.sleep(4)
driver.save_screenshot("chart.png")
```

**PITFALL — `--single-process` flag is REQUIRED** on Termux Android. Without it, the Chrome renderer process is sandboxed and cannot make network requests — pages time out with "Timed out receiving message from renderer". This does NOT apply on desktop Linux.

### Method 2: Telethon (MTProto API — requires phone login)

```python
from telethon import TelegramClient

client = TelegramClient("session", API_ID, API_HASH)
await client.start(phone="+8490...")
channel = await client.get_entity("tchannelt68")

async for msg in client.iter_messages(channel, limit=10):
    if msg.media and hasattr(msg.media, 'photo'):
        path = await client.download_media(msg, "chart_{msg.id}.jpg")
```

**PITFALL — Login codes expire quickly.** The `send_code_request()` + `sign_in()` must happen in the SAME script execution. Use a two-step approach: save the `phone_code_hash` from `send_code_request()` to a file, then read it back in the second execution with the user's code.

**PITFALL — `AuthMethods.start() got an unexpected keyword argument 'code'`** — Some Telethon versions do not accept `code=` in `.start()`. Use the two-step sign_in:
```python
sent = await client.send_code_request(phone)
await client.sign_in(phone, code, phone_code_hash=sent.phone_code_hash)
```

### Method 3: Forward to Bot (simplest for non-technical users)

Ask the user to forward 2-3 images from the Telegram channel directly to the current chat. The agent can then download them from the message attachments.

### Crop & Post

```python
from PIL import Image
img = Image.open("post_4504.png")
# MT4 mobile screenshot crop values (1050x741 -> 1040x398):
cropped = img.crop((5, 138, w - 5, h - 205))
cropped.save("clean_chart.png")
```

## 9. Monetization & Kiếm tiền

### Các chương trình (2026)

| Program | Yêu cầu tối thiểu |
|---------|-------------------|
| **Stars** (tip) | 500 followers, 30 ngày |
| **Content Monetization** | Invite-only, thường 5K+ followers + 60K phút xem |
| **Fan Subscriptions** | 10K followers + 50K engagements hoặc 180K phút xem |
| **Brand deals** | Không yêu cầu tối thiểu — cần traffic |

### CPM theo thị trường

| Thị trường | CPM | Ghi chú |
|-----------|-----|---------|
| 🇺🇸 Mỹ | $20-30 | Cao nhất, cạnh tranh cao |
| 🇯🇵 Nhật | $8-12 | Trung bình |
| 🇿🇦 Nam Phi | ~$4 | Thấp nhưng dễ kiếm followers |
| 🌍 Toàn cầu | ~$6.59 | Trung bình |

### Niche phổ biến

| Niche | Kiếm tiền | Hoa hồng |
|-------|----------|---------|
| **Finance/Forex** | Affiliate broker (Exness, eToro) | $200-500/lead |
| **AI/Tech News** | Ad revenue + tool affiliate | $5-20 CPM |
| **Make Money Online** | Digital products + ads | Traffic cao |

### Gắn link Affiliate vào auto-post

```python
post += f"""
💸 Trade with Exness — low spreads, fast execution.
👉 Sign up: {AFFILIATE_LINK}

#Forex #ForexTrading #Exness
"""
```

### Lưu ý page mới

- **Không chèn link affiliate** trong 1-2 tuần đầu — tránh shadow ban
- Để link trong bio/page info thay vì trong post
- Đăng thủ công vài bài đầu để Facebook xây dựng trust

## 10. Lưu ý bảo mật

- Không hardcode token trong script
- Dùng env vars hoặc file config với permissions 600
- User token dùng làm source of truth, page token lấy động mỗi lần

## 11. Facebook Detects AI-Generated Content

**Vấn đề:** Từ 2025-2026, Facebook tự động gắn label "AI generated" lên ảnh do AI tạo (kể cả ảnh generate từ công cụ như FLUX, Midjourney, DALL-E, và cả ảnh text-as-image tạo bằng Pillow với nền tối + chữ trắng). Bài bị gắn label AI → giảm reach nghiêm trọng.

**Biểu hiện:** Admin thấy bài, người khác vào page không thấy hoặc thấy có nhãn "AI" trên ảnh.
**Confirmed:** Screenshot từ Google News thật (chụp bằng Selenium) KHÔNG bị gắn AI label — đây là giải pháp hiệu quả nhất.

**Giải pháp — Screenshot Posts:**

Thay vì tạo ảnh bằng AI, dùng Selenium/Playwright để chụp screenshot web báo thật (Google News, BBC, TechCrunch) rồi đăng ảnh screenshot đó:

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument('--headless=new')
options.add_argument('--no-sandbox')
options.add_argument('--window-size=480,900')

driver = webdriver.Chrome(service=Service('/usr/bin/chromedriver'), options=options)
driver.get('https://news.google.com/topics/...')
time.sleep(5)
driver.save_screenshot('/tmp/news.png')
driver.quit()

# Post to Facebook
with open('/tmp/news.png', 'rb') as f:
    requests.post(f'https://graph.facebook.com/v22.0/{PAGE_ID}/photos',
        files={'source': f},
        data={'message': "Today's Top Tech News", 'access_token': PAGE_TOKEN})
```

**Ưu điểm:**
- ✅ Facebook không gắn label AI (vì là ảnh chụp thật)
- ✅ Post qua API vẫn OK — chỉ cần đổi từ text/image-gen sang screenshot
- ✅ Chi phí: 0 — chỉ cần Chromium + Selenium

**Lưu ý:**
- Termux Android có thể chạy Chromium + Selenium headless (cần Xvfb + --single-process)
- Android có thể giết background process — dùng Hermes cron trên Termux
- Nếu không có browser => dùng `requests` tải ảnh từ Pexels (free stock photo) làm nền + text overlay bằng Pillow (tránh AI detection bằng cách dùng ảnh thật làm nền)

## 12. Selenium Facebook Login — Blocked by CAPTCHA

Facebook actively blocks automated login attempts with **Arkose Labs MatchKey CAPTCHA**. This is a non-standard CAPTCHA that cannot be bypassed with Selenium.

**What happens:**
1. Selenium opens facebook.com/login
2. Fills email + password → submits form
3. Instead of redirecting to feed, Facebook shows Arkose Labs challenge
4. The challenge is a JavaScript-based image matching game
5. No `input` fields to automate — it's a visual puzzle

**This blocks ALL automation on Termux Android** because:
- Termux has no desktop environment → Xvfb is needed but still triggers detection
- Facebook detects `navigator.webdriver` flag even when hidden
- Headless Chrome has detectable fingerprints
- Android Chrome on Termux is detected as unusual (ARM architecture, mobile user agent)
- **Confirmed in practice (July 2026):** Every login attempt on Termux hits Arkose Labs. Even with stealth techniques (proper user-agent, excludeSwitches, JavaScript overrides). The only way past it is a trusted session with saved cookies.

**Known working approaches (partial):**
1. **Windows VPS with Playwright** — full desktop Chrome, login once, save profile, reuse cookies
2. **Persistent Chrome profile** — use `--user-data-dir` to save cookies across sessions. First login requires manual 2FA confirmation on phone, subsequent runs use saved session
3. **Mobile app login** — cannot be automated

**Bottom line:** If you need browser-based Facebook interaction (commenting on other pages, posting stories, etc.), you need a Windows VPS. Termux + Selenium cannot bypass the CAPTCHA.

## 13. User Preferred Workflow: Manual Copy-Paste (Cost-Sensitive)

For cost-sensitive users who don't want to pay for automation infrastructure, the **manual copy-paste** workflow is the most practical approach. **This is the ONLY reliable way to make posts visible to non-followers on Facebook New Pages Experience.** API posts are hidden from non-followers even on pages with 3,000+ followers and 26+ talking-about — confirmed in practice July 2026. The issue is the API posting method, not page age or follower count.

### Workflow
1. **Agent writes content** — compose the Facebook post (news digest, hot topic, etc.)
2. **User copy-pastes to Facebook** — manually paste into the Facebook app or browser
3. **No API calls** — avoids Facebook's API visibility restrictions
4. **No Selenium** — avoids CAPTCHA headaches (Arkose Labs blocks all automated logins on Termux)
5. **Zero cost** — no VPS, no proxy, no LLM tokens for posting

### When to Use This

| Scenario | Recommend |
|----------|-----------|
| New page with few followers | ✅ Manual paste — only way non-followers see content |
| Established page (3K+ followers; still affected) | ✅ Manual paste — API posts still hidden from non-followers |
| No Windows VPS available | ✅ Manual paste — only option that works |
| Cost-sensitive user | ✅ Manual paste — zero cost |
| Daily content needed (1 post/day) | ✅ Agent writes → user posts |
| Windows VPS + Playwright available | ❌ Automate instead |
| 10+ posts/day needed | ❌ Must automate somehow |

### Content Frequency
- **Daily digest:** 1 post/day (agent writes, user posts)
- **Hot news:** Agent monitors and alerts user when something big breaks
- **Format:** Keep consistent with page's existing style (emoji + date + hashtags)

### Limitations
- User must be available to post (not hands-off)
- Timing depends on user's schedule
- Not scalable to many pages simultaneously
