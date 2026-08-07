# Google Gemini API — Endpoint & Model Reference

*Verified: July 21, 2026 — from Termux (Android ARM64)*

## Base URL

```
https://generativelanguage.googleapis.com/v1beta/
```

Auth via query param or header:
- `?key=YOUR_API_KEY` (query param)
- `x-goog-api-key: YOUR_API_KEY` (header)

## Model Inventory (AI Studio Key)

All image-capable models visible with the standard AI Studio API key:

| Model API ID | Display Name | Free Tier | Notes |
|---|---|---|---|
| `gemini-2.5-flash-image` | Gemini 2.5 Flash Preview Image | ✅ 500/day | Main free option (Nano Banana) |
| `gemini-3.1-flash-image` | Gemini 3.1 Flash Image | ❌ | Nano Banana 2, paid only |
| `gemini-3.1-flash-image-preview` | Gemini 3.1 Flash Image Preview | ❌ | Preview, paid only |
| `gemini-3.1-flash-lite-image` | Gemini 3.1 Flash Lite Image | ❌ | Paid only |
| `gemini-3-pro-image` | Gemini 3 Pro Image | ❌ | Prem. 4K (Nano Banana Pro) |
| `gemini-3-pro-image-preview` | Gemini 3 Pro Image Preview | ❌ | Preview, paid only |
| `nano-banana-pro-preview` | Gemini 3 Pro Image Preview | ❌ | Alias for above |
| `imagen-4.0-generate-001` | Imagen 4 Standard | ❌ | Vertex-hosted |
| `imagen-4.0-fast-generate-001` | Imagen 4 Fast | ❌ | Vertex-hosted |
| `imagen-4.0-ultra-generate-001` | Imagen 4 Ultra | ❌ | Vertex-hosted |

## Image Generation Endpoints (Tested)

| Endpoint | Method | Result |
|---|---|---|
| `v1beta/models/gemini-2.5-flash-image:generateContent` | POST | ✅ Valid — returns 429 if quota exhausted |
| `v1beta/models/gemini-3.1-flash-image-preview:generateContent` | POST | ✅ Valid — returns 429 if quota exhausted |
| `v1beta/models/gemini-3.1-flash-lite-image:generateContent` | POST | ✅ Valid — returns 429 if quota exhausted |
| `v1beta/openai/images/generations` | POST | ❌ 404 — OpenAI compat broken for images |
| `v1/models/imagen-3.0-generate-001:predict` | POST | ❌ 404 — Imagen 3 shut down |

## Free Tier Quota Errors

All three accessible free-tier models return the same 429 pattern:

```json
{
  "error": {
    "code": 429,
    "message": "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 0, model: gemini-2.5-flash-preview-image",
    "status": "RESOURCE_EXHAUSTED"
  }
}
```

Key observations:
- Model name in error may differ slightly from API ID (`gemini-2.5-flash-preview-image` vs `gemini-2.5-flash-image`) — use the shorter non-preview ID in requests
- Quota resets daily
- Separate daily and per-minute quotas (both reported when exhausted)
- Retry-After is reported in seconds in the `RetryInfo` detail

## Auth Methods

| Method | Works? |
|---|---|
| `?key=API_KEY` in query string | ✅ Yes |
| `x-goog-api-key` header | ✅ Yes |
| `Authorization: Bearer ...` | ✅ For OAuth tokens |
| OpenAI-compatible auth | ❌ Not for image endpoints |
