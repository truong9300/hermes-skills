# Free Image Generation for Video Backgrounds

Tổng hợp các option tạo ảnh AI miễn phí / giá rẻ để làm nền video.

## So sánh chi phí

| Model | Nền tảng | Giá/ảnh | Ghi chú |
|-------|:--------:|:-------:|---------|
| **Gemini 2.5 Flash Image** | Google (free) | **$0** | 500 ảnh/ngày free |
| **Gemini SVG + cairosvg** | Google (free) | **$0** | Via Gemini text → SVG → PNG |
| **SDXL Turbo** | DeepInfra | ~$0.0002 | Cần DeepInfra API key |
| **FLUX Schnell** | DeepInfra | ~$0.0004 | Nhanh, chất lượng khá |
| **FLUX 2 Klein 9B** | FAL (image_generate tool) | ~$0.01-0.03 | Qua Nous subscription |
| **Google FLow (labs.google/fx)** | Google | Subscription 💰 | **Not free** — cần Google AI subscription |

## Gemini Image API (ưu tiên #1 — free 500 ảnh/ngày)

```bash
API_KEY="..."
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent" \
  -H "x-goog-api-key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{"parts": [{"text": "prompt here"}]}],
    "generationConfig": {"responseModalities": ["IMAGE"]}
  }' -o response.json
```

**Image extraction from JSON (base64 inline):**
```python
import json, base64
data = json.load(open("response.json"))
candidates = data.get("candidates", [])
if candidates:
    parts = candidates[0]["content"]["parts"]
    for p in parts:
        if "inlineData" in p:
            img_data = base64.b64decode(p["inlineData"]["data"])
            open("output.png", "wb").write(img_data)
```

### PITFALL — Quota 429
- Gemini free tier: 500 images/day. Khi hết quota, response trả về error code 429.
- Model name cần đúng: `gemini-2.5-flash-image`. Dùng sai model → 404.
- Key gotcha: dùng `x-goog-api-key` header (không `?key=` URL param).
- Endpoint: `v1beta/` KHÔNG phải `v1/`.

## Google FLow (labs.google/fx/vi/tools/flow) — KHÔNG FREE

Từ giữa 2026, Google FLow chuyển sang mô hình **subscription**. Trang web hiển thị:
- "Khám phá các gói thuê bao AI của Google"
- "Features may vary by Google AI subscription tier"
- Menu "Pricing" hiển thị công khai

**Kết luận:** Bỏ qua Google FLow nếu không có subscription. Dùng Gemini API hoặc FLUX (nếu user OK).

## Playwright Google Login (cho các service cần auth)

Khi cần đăng nhập Google tự động (cho FLow, AI Studio, v.v.):

```python
from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        user_data_dir="/path/to/profile",
        headless=True,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        viewport={"width": 1440, "height": 900},
    )
    page = browser.pages[0]
    
    # Go to service URL → click sign-in → redirected to accounts.google.com
    page.goto("https://...", wait_until="commit", timeout=15000)
    time.sleep(3)
    
    # Fill email
    page.fill('input[name="identifier"]', EMAIL)
    page.click("#identifierNext button")
    time.sleep(4)
    
    # Fill password
    pw = page.query_selector('input[name="Passwd"]')
    if pw:
        pw.fill(PASS)
        page.click("#passwordNext button")
        time.sleep(6)
    
    # Handle 2FA (user must approve on phone)
    if "challenge" in page.url:
        print("2FA needed — approve on phone!")
        page.wait_for_url("**/desired-path**", timeout=120000)
```

**PITFALLS:**
- Google blocks headless Chromium với "Couldn't sign you in. This browser or app may not be secure."
- **Fix:** Dùng `launch_persistent_context` với `--disable-blink-features=AutomationControlled`, inject `Object.defineProperty(navigator, "webdriver", {get: () => undefined})`.
- Profile temp cần lưu persistent (`~/.playwright_google/`) để giữ session sau 2FA.
- Button IDs: `#identifierNext` (email), `#passwordNext` (password) — luôn dùng ID thay vì text selector (vì text thay đổi theo locale).
