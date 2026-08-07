# LLM Router — Free Model Proxy

Zero-dependency OpenAI-compatible router that load-balances across free/cheap LLM providers with auto-fallback on rate limits.

## Why

OpenRouter is great but even cheap models cost something. This router chains free tiers (Gemini, Groq, GitHub Models) with cheap fallbacks (DeepSeek) so you never hit a hard paywall during development.

## Supported Providers

| Provider | Models | Rate Limit | Cost | Key Location |
|----------|--------|:----------:|:----:|--------------|
| **Google Gemini** | `gemini-2.5-flash`, `gemini-2.0-flash` | 60 rpm | Free | aistudio.google.com/apikey |
| **Groq** | `llama-3.3-70b`, `mixtral-8x7b`, `llama-3.1-8b` | 30 rpm | Free | console.groq.com/keys |
| **DeepSeek** | `deepseek-chat`, `deepseek-reasoner` | 500 rpm | $0.14/M tok | platform.deepseek.com |

## Setup

```bash
cd ~/llm-router
cp .env.example .env
# Edit .env — add your API keys (one is enough to start)
export $(grep -v '^#' .env | xargs)
python3 router.py
```

## Usage

```bash
# List models
curl http://localhost:8080/v1/models

# Chat completion (OpenAI-compatible)
curl http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "Xin chào"}]
  }'

# Health check
curl http://localhost:8080/health
```

## Integration with Hermes

Set Hermes to use the router as a custom provider:
```yaml
# ~/.hermes/config.yaml
model:
  provider: custom:llm-router
  base_url: http://localhost:8080
  # No api_key needed — the router handles keys internally
```

Or use via terminal/execute_code by setting `OPENAI_BASE_URL=http://localhost:8080/v1`.

## Auto-Fallback Behavior

The router tries the requested model first. On 429 (rate limited) or any provider error, it falls through to the next available provider with a configured API key. This means:

1. Start Gemini → hit 60 rpm → auto-fall back to Groq → hit 30 rpm → DeepSeek (paid fallback)
2. If ALL providers are exhausted, returns 503 with the last error message

## Architecture

Single-file Python server using only stdlib (`http.server`, `urllib.request`). No pip dependencies. ~200 lines.

- `router.py` — the server
- `models.py` — model routing table
- `.env.example` — template for API keys

## PITFALL — Gemini OpenAI-compat endpoint returns HTTP 400

Do NOT call `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions?key=...` — it returns **HTTP 400 Bad Request** even with valid free-tier keys (the OpenAI-compatible shim on the v1beta path is unreliable for free keys). Instead use the **native REST endpoint** and translate messages yourself:

```python
import urllib.request, json

def call_gemini(key, model_id, messages):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={key}"
    # OpenAI-format messages -> Gemini format
    gemini_contents = [
        {"role": m["role"], "parts": [{"text": m["content"]}]}
        for m in messages
    ]
    data = json.dumps({"contents": gemini_contents}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = json.loads(resp.read())
    # Gemini response -> OpenAI format
    text = ""
    if raw.get("candidates"):
        parts = raw["candidates"][0].get("content", {}).get("parts", [])
        text = " ".join(p.get("text", "") for p in parts)
    return {"choices": [{"message": {"role": "assistant", "content": text}}]}
```

Supported free Gemini models that work on this endpoint: `gemini-2.5-flash`, `gemini-2.0-flash`. Note: free tier does not honor a `system` role well — fold system instructions into the first `user` message if needed.
