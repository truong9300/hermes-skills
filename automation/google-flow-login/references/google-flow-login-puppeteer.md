# Google FLow Login via Puppeteer-Stealth

## Tổng Quan

Google FLow (labs.google/fx/vi/tools/flow) yêu cầu đăng nhập Google với tài khoản có subscription (Google One AI, Pro). Headless browser bị Google chặn ở nhiều lớp.

## Vấn Đề Gặp Phải

| Công cụ | Kết quả | Lý do |
|---------|:-------:|-------|
| Playwright Chromium | ❌ | "Couldn't sign you in" — headless detection |
| Playwright Firefox | ❌ | CTA không redirect login |
| Selenium (Termux) | ❌ | Unsupported platform aarch64 |
| Puppeteer thường | ❌ | "This browser may not be secure" |
| **Puppeteer + stealth plugin** | ✅ | **Qua mặt được** Google sign-in page |
| 2FA phone prompt | ⚠️ | Bị chặn sau nhiều lần thử ("too many attempts") |

## Công Nghệ Đúng

```bash
npm install puppeteer-extra puppeteer-extra-plugin-stealth
```

## Luồng Đăng Nhập

1. Mở landing page → click "Create with Google Flow"
2. Redirect đến `accounts.google.com` sign-in page
3. Nhập email → Next → nhập password → Next
4. 2FA challenge:
   - Nếu phone prompt available: số matching hiện trên browser, user cần tap số đó trên điện thoại
   - Nếu phone prompt bị block ("too many attempts"): click "Get a verification code" → check recovery email
5. Sau 2FA, redirect về AI Test Kitchen / Google FLow project

## Lưu Ý Quan Trọng

- **2FA timeout ngắn** (~2 phút) — cần show số matching cho user ngay
- **Anti-detection không đủ nếu đăng nhập quá nhiều lần** — Google sẽ chặn IP và tài khoản
- **Khi bị chặn:** "Couldn't sign you in. This browser or app may not be secure."
- **Sau 3-5 lần thử:** Phone prompt bị vô hiệu hoá, chỉ còn verification code qua email
- **Tài khoản Pro trả phí** — không nên thử nhiều lần, dễ bị Google flag suspicious activity

## Script Mẫu

Xem `scripts/pup_flow.js` trong cùng skill này.
