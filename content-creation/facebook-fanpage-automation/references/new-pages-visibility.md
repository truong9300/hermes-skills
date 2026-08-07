# Facebook New Pages Experience — Post Visibility Issue

## The Problem

Facebook's "New Pages Experience" (rolled out 2023-2024) hides **posts made via API** from non-followers who visit the page. This applies to BOTH new pages AND established pages:

- ✅ Posts visible to the page admin
- ❌ Posts invisible when viewed from another Facebook account
- ✅ **Manual posts** (made through Facebook app/browser) visible to everyone
- ❌ **API posts** (made through Graph API) invisible even on pages with 3,000+ followers

## Key Findings (July 2026)

| Scenario | API Post Visible? | Manual Post Visible? |
|----------|------------------|---------------------|
| New page (0 followers) | ❌ | ✅ |
| Established page (3K followers) | ❌ | ✅ (confirmed) |
| Photo post via API | ❌ | ✅ |
| Text post via API | ❌ | ✅ |
| Screenshot via API | ❌ | ✅ |
| Shared to personal timeline | ❌ (if from API) | ✅ (if manual) |

**Bottom line:** Facebook specifically suppresses Graph API posts, not browser posts. This is independent of follower count.

## Root Cause

Facebook's algorithm treats API-made posts differently from manually-made ones. The New Pages Experience checks the `is_automated` flag (or equivalent) on the post and suppresses it from non-followers' views. This applies regardless of page category, follower count, or post type.

## What Works

| Method | Timeline | Notes |
|--------|----------|-------|
| **Manual post** (app/browser) | Immediate | ✅ Only reliable method |
| **Copy-paste content** from agent | Immediate | Agent writes, user pastes |
| Invite friends to like page | Immediate | Helps algorithm over time |
| Manual posting for 7-14 days | 1-2 weeks | Builds trust with algorithm |

## What DOESN'T Work

- **Changing posting method** (feed → photos → stories) — API posts are always suppressed
- **Changing page category** — helps distribution but won't bypass API suppression
- **Text-to-image or screenshot via API** — still an API post
- **Growing followers** — 3K+ followers still get API posts suppressed
- **Selenium browser automation** — blocked by Arkose Labs CAPTCHA

## Page Category Impact

Wrong category **amplifies** the suppression. If an AI news page is set to "Financial Services" (Dịch vụ tài chính), Facebook applies stricter scrutiny on top of the API suppression:
- Reach is further reduced
- Posts may take longer to appear even for followers
- Algorithm treats the page as higher-risk

**Fix:** Set the correct category manually in Facebook app: Settings → Edit Page Info → Category. For AI/news: "Science & Technology" or "News & Media".

## Practical Workflow

Since automation via Selenium is blocked by CAPTCHA and API posts are suppressed:

```
Agent writes content → user copy-pastes to Facebook app → visible to everyone
```

This is the only reliable workflow until Facebook changes its policy.
