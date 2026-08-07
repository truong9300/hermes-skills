# DeepInfra Image Generation — Cheapest Bulk Option (2026)

## Pricing

SDXL Turbo via DeepInfra: **$0.0002/image** — cheapest option available.

| Model | Provider | Price/image | Cost per 10,000 |
|-------|----------|:-----------:|:----------------:|
| **SDXL Turbo** | DeepInfra | **$0.0002** | **$2** 🏆 |
| FLUX.1 Schnell | DeepInfra | $0.0005 | $5 |
| Janus Pro 1B | DeepInfra | $0.0005 | $5 |
| FLUX.2 Klein 9B | FAL (Nous) | $0.015 | $150 |
| GPT Image 1 Mini | OpenAI | $0.005 | $50 |

## Setup

```bash
# Sign up at https://deepinfra.com (GitHub login)
# Get API key from Dashboard → API Keys
export DEEPINFRA_API_KEY="your-key-here"
```

## API Usage

```python
import requests

response = requests.post(
    "https://api.deepinfra.com/v1/inference/black-forest-labs/FLUX-1-schnell",
    headers={"Authorization": f"Bearer {DEEPINFRA_API_KEY}"},
    json={"input": {"prompt": "your prompt here"}}
)
image_url = response.json()["images"][0]["url"]
```

For SDXL Turbo:
```python
response = requests.post(
    "https://api.deepinfra.com/v1/inference/stabilityai/sdxl-turbo",
    headers={"Authorization": f"Bearer {DEEPINFRA_API_KEY}"},
    json={"input": {"prompt": "your prompt here"}}
)
```

## When to Use

- **Bulk image gen** (>100 images) — DeepInfra SDXL Turbo at $2/10k images
- **High quality** (<100 images) — FLUX via Nous at $0.015/image
- **Free** — Pexels stock photos at $0 (best for backgrounds)

## Limitation

SDXL Turbo quality is lower than FLUX. Best for backgrounds, thumbnails, and content where fine detail isn't critical.
