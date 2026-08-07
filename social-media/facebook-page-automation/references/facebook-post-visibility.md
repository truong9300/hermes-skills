# Facebook Post Visibility — API vs Browser

## The Core Problem

Posts made via Graph API (`/{page-id}/feed` or `/{page-id}/photos`) return `{"id": "..."}` and are visible to the page admin, but **do NOT appear when the page is viewed from another Facebook account** that doesn't follow the page.

This affects:
- New pages with 0 followers → expected, Facebook algorithm hides content
- **Existing pages with 3K+ followers** → surprising but confirmed. Even Forex 4 Daily (3K followers) has the same issue.

## Root Cause

Facebook's **"New Pages Experience"** suppresses API-posted content from non-followers. This is not a shadowban or restriction — it's the default algorithm behavior for API posts.

## Tested Approaches (All Failed)

| Approach | Result |
|----------|--------|
| API text post (`/feed`) | ❌ Hidden from non-followers |
| API photo post (`/photos`) | ❌ Hidden from non-followers |
| API with real screenshot image | ❌ Hidden from non-followers |
| Screenshot post (Google News) | ❌ Hidden from non-followers |
| Share to personal timeline | ❌ Hidden from friends too |

## What DOES Work (Partially)

1. **Manual post from Facebook app** — posts made manually by the admin show up. But even then, reach to non-followers is limited by algorithm.
2. **Get followers/likes** — once people follow the page, they see posts. Getting initial followers is the only real solution.
3. **Engagement** — posts with comments/shares get shown to more people.

## Category Matters

Changing page category from "Financial Services" (Dịch vụ tài chính) to "Science & Technology" (Khoa học & Công nghệ) improved the situation. Facebook applies stricter rules to financial categories.

## Conclusion

The visibility issue is **not solvable by changing posting method** (API vs browser, text vs image, AI vs screenshot). It is Facebook's algorithm for page content distribution. The only lever is growing followers and engagement.
