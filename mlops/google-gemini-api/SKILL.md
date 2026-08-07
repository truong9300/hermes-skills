---
name: google-gemini-api
description: Google Gemini Developer API integration — image generation (Nano Banana), model discovery, free-tier rate limits, auth via AI Studio API keys, and response decoding.
category: mlops
tags: [gemini, google, ai-studio, imagen, nano-banana, image-generation, api, curl, termux]
triggers:
  - "generate images via Google Gemini API"
  - "test Google AI Studio API key"
  - "call Gemini image generation from curl"
  - "find free image generation API"
  - "Nano Banana API"
  - "Gemini Flash Image API"
---

# Google Gemini API Integration

This skill covers interacting with Google's **Gemini Developer API** (Gemini AI) for text and image generation, with emphasis on **free-tier image generation** through the Gemini 2.5 Flash Image (Nano Banana) model.

## Architecture Overview

Google's Gemini API stack for image generation has multiple model families:

| Model Family | API ID | Free Tier | Notes |
|---|---|---|---|
| **Gemini 2.5 Flash Image (Nano Banana)** | `gemini-2.5-flash-image` | ✅ ~500 img/day | The only free API-tier model for image gen |
| Gemini 3.1 Flash Image (Nano Banana 2) | `gemini-3.1-flash-image` | ❌ Paid only | Higher quality, no free API tier |
| Gemini 3.1 Flash Lite Image | `gemini-3.1-flash-lite-image` | ❌ Paid only | Cheaper paid option |
| Gemini 3 Pro Image (Nano Banana Pro) | `gemini-3-pro-image-preview` | ❌ Paid only | Premium 4K output |
| Imagen 4 models | `imagen-4.0-*-001` | ❌ Paid, Vertex-hosted | Shutting down Aug 2026 |
| Imagen 3 / older | — | ❌ Shut down | Completely dead endpoint |

> ⚠️ The old Imagen `:predict` endpoint (e.g. `imagen-3.0-generate-001:predict`) returns **404**. It has been shut down. Migrate to `generateContent` with `gemini-2.5-flash-image`.

## API Key

Obtain a key from **[Google AI Studio](https://aistudio.google.com/apikey)**. No credit card required for the free tier.

```bash
export GEMINI_API_KEY="your-key-here"
```

## Image Generation (Nano Banana)

### Correct Endpoint

```
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent
```

### Minimal Curl Call

```bash
curl -s -X POST \
  "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{
      "parts": [
        {"text": "A cute paper cutout style fox in a forest, vibrant colors"}
      ]
    }],
    "generationConfig": {
      "responseModalities": ["IMAGE"],
      "imageConfig": {
        "aspectRatio": "1:1",
        "imageSize": "1024"
      }
    }
  }'
```

### Key Parameters

| Parameter | Location | Values | Description |
|---|---|---|---|
| `responseModalities` | `generationConfig` | `["IMAGE"]` | REQUIRED to get image output |
| `aspectRatio` | `generationConfig.imageConfig` | `1:1`, `16:9`, `9:16`, `4:3`, `3:2`, `4:5`, `5:4`, `3:4`, `21:9` | Output aspect ratio |
| `imageSize` | `generationConfig.imageConfig` | `512`, `1024` (default) | Resolution in pixels (Nano Banana max: 1024) |

### Response Format

Successful response (200) returns JSON with base64-encoded image in `inlineData`:

```json
{
  "candidates": [{
    "content": {
      "parts": [{
        "inlineData": {
          "mimeType": "image/png",
          "data": "base64-encoded-data..."
        }
      }]
    }
  }]
}
```

### Decoding the Image (Bash + Python)

```bash
curl -s ... | python3 -c "
import json, sys, base64
data = json.load(sys.stdin)
for c in data.get('candidates', []):
    for part in c.get('content', {}).get('parts', []):
        if 'inlineData' in part:
            img = base64.b64decode(part['inlineData']['data'])
            with open('output.png', 'wb') as f:
                f.write(img)
            print(f'Saved: output.png ({len(img)} bytes)')
"
```

## Error Handling

### HTTP 429 — Quota Exceeded (Most Common)
The free tier has been exhausted. The response body tells you which quota and model.

```json
{
  "error": {
    "code": 429,
    "message": "Quota exceeded for metric: generate_content_free_tier_requests, limit: 0, model: gemini-2.5-flash-preview-image",
    "status": "RESOURCE_EXHAUSTED"
  }
}
```

**Fixes:**
- Wait for daily quota reset (free tier resets daily)
- Use a different Google AI Studio API key
- Check quota at https://ai.dev/rate-limit

### HTTP 404 — Endpoint Not Found
Usually means the model ID or endpoint path is wrong. Double-check:
- The model name in the URL path (e.g. `gemini-2.5-flash-image`, not `imagen-3.0-generate-001`)
- The API version prefix (`v1beta/`)
- The method suffix (`:generateContent`, not `:predict`)

## Model Discovery

List all available models (including image models) tied to your API key:

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=$GEMINI_API_KEY" \
  | python3 -m json.tool
```

Filter for image-capable models:

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=$GEMINI_API_KEY" \
  | python3 -c "
import json, sys
for m in json.load(sys.stdin).get('models', []):
    n = m['name']
    if any(x in n.lower() for x in ['image', 'imagen', 'banana']):
        print(n, '-', m.get('description','')[:100])
"
```

## Pitfalls

1. **Imagen `:predict` endpoint is DEAD.** Don't try it. Returns 404. Use `:generateContent` with Gemini image models.
2. **`responseModalities: ["IMAGE"]` is REQUIRED.** Without it, the API returns text-only responses, no image data.
3. **Gemini 3.x image models have NO free tier.** Only `gemini-2.5-flash-image` (Nano Banana v1) provides free API access.
4. **Preview models get renamed.** The model returned in error messages may be `gemini-2.5-flash-preview-image` while the API model ID is `gemini-2.5-flash-image`. Use the non-preview ID.
5. **The OpenAI-compatible endpoint is unreliable for images.** `POST /v1beta/openai/images/generations` returns 404 for many image models. Use the native Gemini endpoint instead.
6. **All generated images include an invisible SynthID watermark.** This is automatic and unavoidable.
7. **Free-tier data may be used for model training.** Check Google's terms if this is a concern.

## Free Tier Limits (Verified)

| Limit | Value |
|---|---|
| Max images per day | ~500 at 1024x1024 |
| Max request rate | ~10 RPM |
| Max resolution | 1024x1024 |
| Account needed | Google (via AI Studio) |
| Credit card required | No |
| Image format | PNG (base64) |

## Related Scripts

See `scripts/gemini-image-gen.sh` — a ready-to-use bash script that wraps the API call with proper error handling and image decoding.
