# Personal Timeline Posting — Limitations

**Bottom line: Posting to a personal Facebook timeline via automation is NOT possible with current Facebook API restrictions.**

## Why It Doesn't Work

| Approach | Result |
|----------|--------|
| **Graph API** (`/me/feed` with user token) | Requires `publish_to_actions` permission — deprecated and no longer grantable. App Review rejects it. |
| **Selenium/Playwright** (browser automation) | Facebook's www page is too heavy for Termux Chromium (renderer crashes). On desktop it works but Facebook actively detects and blocks automated logins. |
| **curl + mbasic login** | Facebook blocks non-browser User-Agents. Returns "Lỗi" interstitial or redirects to CAPTCHA. |
| **Android `input tap`** | Facebok app not installed by default. Even if installed, coordinate-based tapping is extremely fragile and breaks with any UI update. |

## What You CAN Automate

- ✅ **Fanpage posts** (via Graph API with `pages_manage_posts`) — fully automated, works reliably
- ✅ **Page images** (via `/photos` endpoint with multipart upload)
- ✅ **Multiple pages** from a single user token
- ✅ **Cron-scheduled daily posting**

## If You Must Post to Personal Timeline

1. **Post manually from the Facebook app** — 15 seconds, most reliable
2. **Use a dedicated Windows VPS with Playwright** (not Termux) — Facebook may still detect and block
3. **Use the Graph API with a properly reviewed app** that has `publish_to_actions` — requires submitting to Facebook App Review
