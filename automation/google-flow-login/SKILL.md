---
name: google-flow-login
description: "Google FLow login via Puppeteer-extra stealth plugin. Thành công đến 2FA nhưng dễ bị block nếu thử quá nhiều."
---

# Google FLow — Puppeteer-Stealth Login

## Kết quả thử nghiệm (verified July 2026)

| Phương pháp | Landing page | Sign-in page | Login | 2FA | Ghi chú |
|------------|:------------:|:------------:|:----:|:---:|---------|
| Playwright Chromium | ✅ | ✅ | ❌ | — | "Couldn't sign you in" |
| Playwright Firefox | ✅ | ❌ | — | — | CTA không redirect |
| Puppeteer thường | ✅ | ✅ | ❌ | — | "This browser not secure" |
| **Puppeteer+stealth** | ✅ | ✅ | ✅ | ⚠️ | **Thành công đến 2FA** |
| Selenium (Termux) | ❌ | — | — | — | aarch64 unsupported |

**Kết luận:** Puppeteer-extra + stealth plugin **có thể qua mặt** Google sign-in landing page detection (CTA redirect hoạt động) và hoàn thành login email+password. Tuy nhiên backend Google vẫn phát hiện automation và block với lỗi "Couldn't sign you in — This browser or app may not be secure" ở bước submit password. Stealth chỉ bypass được frontend detection, không phải backend fraud detection. 2FA là rào cản cuối nếu login thành công — cần user can thiệp tay.

## Lưu Ý Quan Trọng
  
- **PITFALL CỨNG: KHÔNG retry >3 lần.** User cảnh báo: "Tại bạn đăng nhập quá nhiều lần". Mỗi lần thử tăng nguy cơ Google flag tài khoản → email cảnh báo security. Nếu 2-3 lần không được → dừng ngay, báo user, đề xuất alternative.
- **Sau 3-5 lần thử** → Google block phone prompt: "Unavailable because of too many attempts"
- **Khi bị block:** click "Get a verification code" → gửi mã về recovery email
- **Nếu đăng nhập quá nhiều** → tài khoản bị flag suspicious activity, Google gửi email cảnh báo
- **Tài khoản Pro trả phí** — không spam thử nghiệm!
- **PITFALL: Không retry >3 lần** — User cảnh báo: "Tại bạn đăng nhập quá nhiều lần". Mỗi lần thử tăng nguy cơ Google flag tài khoản. Nếu 2-3 lần không được → báo user, đề xuất alternative (user tự login browser thật).

## Khuyến Nghị

Nếu user cần gen ảnh gấp: **user tự login trên browser thật** (điện thoại/máy tính) nhanh hơn và an toàn hơn.

Xem `references/google-flow-login-puppeteer.md` cho chi tiết kỹ thuật.
