# 9Router on Termux Android

9Router is a local AI model router/proxy that provides an OpenAI-compatible endpoint at `localhost:20128`. It routes requests to 40+ LLM providers with auto-fallback, token compression, and multi-account round-robin.

## Known Issues on Termux

| Issue | Symptom | Fix |
|-------|---------|-----|
| **Network-exposed exit** | Starts, prints "⚠ Network-exposed", then exits | Add `--host 127.0.0.1` |
| **Non-TTY exit** | Exits silently in background processes | Add `--tray --skip-update` |
| **No models** | `/v1/models` returns empty | Add provider credentials via dashboard at `http://localhost:20128` |
| **Claude unavailable** | `model_not_found` for claude/* | "No active credentials for provider: anthropic" — no Anthropic key configured |

## Installation

```bash
npm install -g 9router
# Allow postinstall scripts
npm install -g --allow-scripts=9router
```

## Start

```bash
# On Termux (must use --host to avoid network-exposed warning)
9router --port 20128 --host 127.0.0.1 --tray --skip-update

# On desktop/VPS (default host 0.0.0.0 is fine)
9router --port 20128
```

## API Key

```bash
cat ~/.9router/auth/cli-secret
```

## Connect Hermes Agent

```bash
hermes config set model.provider custom
hermes config set model.base_url "http://localhost:20128/v1"
hermes config set model.api_key "$(cat ~/.9router/auth/cli-secret)"
hermes config set model.default "deepseek/deepseek-v4-flash"
```
Requires `/reset` (new session) to take effect.

## Available Models on This Machine (Tested July 2026)

| Model ID | Family | Vision? | Speed | Notes |
|----------|--------|:-------:|:-----:|-------|
| `cx/gpt-5.4-mini` | OpenAI GPT-5.x | ✅ Yes | ⚡ Fast | Image analysis works — tested with Facebook screenshots |
| `cx/gpt-5.4` | OpenAI GPT-5.x | ✅ Yes | ⚡ Fast | |
| `cx/gpt-5.5` | OpenAI GPT-5.x | ✅ Yes | ⚡ Fast | |
| `cx/gpt-5.6-luna` | OpenAI GPT-5.x | ✅ Yes | ⚡ Fast | Best quality |
| `cx/gpt-5.6-terra` | OpenAI GPT-5.x | ✅ Yes | ⚡ Fast | |
| `ds/deepseek-v4-flash` | DeepSeek | ❌ No | ⚡ Fast | Current active model — text only |
| `gemini-2.5-flash` | Google Gemini | ✅ Yes | ⚡ Fast | Through Gemini key in 9Router — text + vision |
| `gemini/gemini-3.1-flash-lite-preview` | Google Gemini | ✅ Yes | ⚡ Fast | Latest Gemini preview |
| `gemini/gemini-3.1-pro-preview` | Google Gemini | ✅ Yes | 🐢 May hit 429 | Pro tier, rate-limited |
| `gemini/gemini-3-flash-preview` | Google Gemini | ✅ Yes | ⚡ Fast | |
| `gemini/gemma-4-31b-it` | Google Gemma | ✅ Yes | ⚡ Fast | Open model, text only test |
| `nvidia/deepseek-ai/deepseek-v4-flash` | DeepSeek (Nvidia) | ❌ No | 🐢 Timeout | Often times out |
| `nvidia/deepseek-ai/deepseek-v4-pro` | DeepSeek Pro | ❌ No | 🐢 Timeout | Too slow for Termux |
| `nvidia/z-ai/glm-5.2` | GLM | ❌ No | 🐢 Slow | Text works but slow |
| `nvidia/moonshotai/kimi-k2.6` | Moonshot Kimi | ❌ 404 | ❌ | Returns HTTP 404 |
| `nvidia/minimaxai/minimax-m2.7` | MiniMax | ❌ Not supported | 🐢 Timeout | |
| `nvidia/minimaxai/minimax-m3` | MiniMax | ❌ Not supported | 🐢 Timeout | |
| `nvidia/nemotron-3-ultra-550b-a55b` | Nvidia Nemotron | ❌ Not supported | 🐢 Timeout | |
| `9router` | Default pass-through | ❌ Parsing error | ❌ | Non-functional — don't use |

**Verdict:** Only `cx/gpt-5.x` (OpenAI ChatGPT) and `gemini-*` models support vision. All `nvidia/` and `ds/` models are text-only. The `9router` default pass-through is broken.

**Claude/Anthropic:** Not available. No credentials configured for provider `anthropic`.

**Codex CLI (OpenAI ChatGPT):** Not available on Termux Android. `npm install -g @openai/codex` installs the Node.js wrapper, but the native ARM64 binary (`@openai/codex-linux-arm64`) does not exist as an optional dependency. Running `codex` gives: `Error: Missing optional dependency @openai/codex-linux-arm64`. Codex requires x86_64 Linux or macOS — the CLI's native binary is not cross-compiled for ARM.

**Default text model:** `ds/deepseek-v4-flash` — fast, reliable, free.

### Gemini Models on 9Router

Gemini models are accessible through 9Router in **two formats**:
1. `gemini-2.5-flash` (bare name — no prefix needed)
2. `gemini/gemini-3.1-pro-preview` (with `gemini/` prefix)

The user's Gemini API key (`AIzaSy...`) is stored in the `Gemini` provider connection. Older models like `gemini-2.0-flash` may hit quota exhaustion (HTTP 429). Use `gemini-2.5-flash` for best balance of speed + availability + vision capabilities.

## Vision / Image Analysis

Only `cx/gpt-5.x` and `gemini-*` models support image inputs. Use a direct API call (does NOT change the running session's model):

```python
import base64, requests

with open("image.jpg", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

payload = {
    "model": "cx/gpt-5.4-mini",  # or "gemini-2.5-flash"
    "messages": [{
        "role": "user",
        "content": [
            {"type": "text", "text": "Describe this image in detail"},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
        ]
    }],
    "max_tokens": 500
}

r = requests.post("http://localhost:20128/v1/chat/completions", json=payload, timeout=30)
result = r.json()["choices"][0]["message"]["content"]
```

**No extra credentials needed** — uses the same API key as the default config.
**Performance:** ~10-15s for a 60KB JPEG screenshot on Termux Android (Cortex-A55, 4GB RAM).

## Adding Custom Providers to 9Router (SQLite)

9Router stores all configuration in a SQLite database at `~/.9router/db/data.sqlite`. You can add custom providers by directly manipulating this database:

### Database Schema

**`providerConnections`** — API keys and auth for each provider:
```
id (UUID), provider (string, e.g. "openai"), authType ("apikey"|"oauth"),
name (human-readable), email, priority (int), isActive (0|1),
data (JSON blob: apiKey, testStatus, providerSpecificData),
createdAt, updatedAt
```

**`providerNodes`** — Model nodes linked to providers:
```
id (UUID or prefix name), type ("openai-compatible"), name (model ID),
data (JSON blob: prefix, apiType, baseUrl, apiKey),
createdAt, updatedAt
```

**`combos`** — Named model groups:
```
id (UUID), name (string), kind, models (JSON array of model IDs),
createdAt, updatedAt
```

### Adding a Custom OpenAI-Compatible Provider

```python
import sqlite3, json, uuid
from datetime import datetime, timezone

conn = sqlite3.connect(os.path.expanduser("~/.9router/db/data.sqlite"))
now = datetime.now(timezone.utc).isoformat()

# 1. Add provider connection
conn.execute('''INSERT INTO providerConnections 
    (id, provider, authType, name, email, priority, isActive, data, createdAt, updatedAt)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
    str(uuid.uuid4()),
    "openai",               # provider type
    "apiKey",               # auth type
    "My Provider",          # display name
    "",                     # email
    1,                      # priority
    1,                      # isActive
    json.dumps({
        "apiKey": "sk-...",
        "testStatus": "active",
        "providerSpecificData": {
            "connectionProxyEnabled": False,
            "connectionProxyUrl": "",
            "connectionNoProxy": ""
        }
    }),
    now, now
))

# 2. Add model node
conn.execute('''INSERT INTO providerNodes 
    (id, type, name, data, createdAt, updatedAt) VALUES (?, ?, ?, ?, ?, ?)''', (
    str(uuid.uuid4()),
    "openai-compatible",
    "my-model",
    json.dumps({
        "prefix": "my-model",
        "apiType": "chat",
        "baseUrl": "https://api.myprovider.com/v1",
        "apiKey": "sk-..."
    }),
    now, now
))

conn.commit()
```

### Pitfalls

- **API key truncation in SQLite:** Keys inserted via the code snippet above use `json.dumps({"apiKey": "..."})`. Make sure you pass the full raw key string, not a pre-truncated variable. The key `sk-1624664f8df88e0d-5cdusa-dad3d768` got stored as `sk-162...d768` in one session because the variable already had `...` in it.
- **Restart required:** 9Router caches the model list in memory. Kill and restart the process after adding a provider for it to appear in `/v1/models`.
- **Provider type "openai":** Custom OpenAI-compatible APIs must use provider type `"openai"`. Using an unrecognized provider type results in "No active credentials for provider: <type>" errors.
- **API key authentication failures:** Even with the correct provider setup, 9Router may still return 401 if the API key uses an unexpected format. Test the raw API key with curl before debugging the 9Router config.

### Checking API Balances

#### DeepSeek
Check balance via direct API call:
```bash
curl -s https://api.deepseek.com/user/balance \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY"
# Returns: {"is_available":true,"balance_infos":[{"currency":"USD","total_balance":"2.19",...}]}
```

Or extract the key from 9Router SQLite and check:
```python
import sqlite3, json, os, urllib.request
conn = sqlite3.connect(os.path.expanduser("~/.9router/db/data.sqlite"))
cur = conn.execute("SELECT data FROM providerConnections WHERE provider='deepseek'")
d = json.loads(cur.fetchone()[0])
key = d["apiKey"]
req = urllib.request.Request("https://api.deepseek.com/user/balance",
    headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
```

#### Gemini
Free tier has 60 req/min. Check remaining quota by attempting a call — 429 means exhausted. No public balance API for free tier.

### Tramai Custom Model

A free Vietnamese model provider at `connect.tramai.tech`:

| Property | Value |
|----------|-------|
| Endpoint | `https://connect.tramai.tech/v1` |
| Model name | `tramai-go` (resolves to `north-mini-code-free`) |
| API key format | `sk-...` |
| Response format | OpenAI-compatible |
| Vision support | ❌ No (text only) |
| Cost | Free |
| Notes | Returns `reasoning_content` in response (thinking tokens) |

**Adding to 9Router (SQLite):** See "Adding Custom Providers" section above. Provider type must be `"openai"`.

**Testing directly** (bypass 9Router):
```bash
curl -s https://connect.tramai.tech/v1/chat/completions \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"tramai-go","messages":[{"role":"user","content":"hi"}],"max_tokens":100,"stream":false}'
```

**Note:** Key "sk-1624664f8df88e0d-5cdusa-dad3d768" was tested July 2026 — may have expired or exhausted quota since then. Check directly if failures occur.

## Data Directory

All 9Router state lives in `~/.9router/`:

```
~/.9router/
├── auth/
│   └── cli-secret     # API key for this instance
├── db/
│   └── data.sqlite    # Provider configs, settings (SQLite)
├── mitm/              # Captured MITM traffic logs
├── logs/              # Server logs
└── runtime/           # Node.js runtime deps
```
