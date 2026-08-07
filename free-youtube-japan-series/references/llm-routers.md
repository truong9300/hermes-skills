# Free LLM Router Options (2026)

## Option A: 9Router (FREE, 57+ providers, 445 models) ⭐ RECOMMENDED

**9Router** (github.com/decolua/9router, 22.1K ⭐, MIT) — smart gateway routing AI requests
across 60+ providers with 3-tier auto-fallback (subscription → cheap → free).
Built-in RTK & Caveman token compression saves 20–65% tokens.
Also handles TTS, STT, Image gen, Video gen, Web Search. OpenAI-compatible endpoint.

### Termux setup (verified working)

```bash
# Step 1: Install
npm install -g 9router

# Step 2: Install native SQLite module (~3 min compile, needs build-essential)
pkg install build-essential
cd /data/data/com.termux/files/usr/lib/node_modules/9router/app
npm install better-sqlite3
```

**Step 3: Patch cli.js for headless Linux/Android** (no system tray)

Edit `/data/data/com.termux/files/usr/lib/node_modules/9router/cli.js`.
Find the `// Tray-only mode` block (around line 692) and add `setInterval(() => {}, 60000);`
right before `return;`:

```javascript
// Before (line ~703):
    return;
// After:
    setInterval(() => {}, 60000);
    return;
```

This keeps the Node.js event loop alive when there's no system tray to hold it open.

**Step 4: Start the server:**
```bash
9router --no-browser --port 20128 --log --skip-update
```

**Step 5: Add API keys via SQLite** (Termux has no browser for the dashboard):

```python
python3 -c "
import sqlite3, uuid, json, datetime
import os

key = 'YOUR_DEEPSEEK_KEY'  # or read from ~/.hermes/.env
conn = sqlite3.connect(os.path.expanduser('~/.9router/db/data.sqlite'))
now = datetime.datetime.now(datetime.UTC).isoformat() + 'Z'

conn.execute('''INSERT INTO providerConnections 
    (id, provider, authType, name, priority, isActive, data, createdAt, updatedAt)
    VALUES (?,?,?,?,?,?,?,?,?)''',
    (str(uuid.uuid4()), 'deepseek', 'apiKey', 'DeepSeek API', 0, 1,
     json.dumps({'apiKey': key, 'baseUrl': 'https://api.deepseek.com'}),
     now, now))
conn.commit()
print('DeepSeek key added')
"
```

### Model naming convention

After adding a provider's API key, models appear as `provider/model-name`:

| Provider | Available models |
|:---------|:----------------|
| DeepSeek | `ds/deepseek-v4-flash`, `ds/deepseek-v4-pro`, `ds/deepseek-chat`, `ds/deepseek-reasoner` |
| OpenAI (if you add key) | `openai/gpt-5.4-mini`, `openai/gpt-4o`, ... |
| Google (if you add key) | `gemini/gemini-2.5-flash`, `gemini/gemini-2.5-pro`, ... |

Only models from configured providers appear in the /v1/models list.
Without any API keys, 9Router shows a catalog of 445 models from 57 providers.
With a key, it filters to only that provider's models.

### Test the setup

```bash
# List models
curl -s http://localhost:20128/v1/models | python3 -m json.tool

# Chat test (may take 15-25s first call)
curl -s --max-time 30 -X POST http://localhost:20128/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"ds/deepseek-v4-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":20}'
```

Note: returns `text/event-stream` (OpenAI streaming format) but generates a final
JSON block when streaming completes.

### Restart 9Router after adding/modifying keys

Kill the old process and start fresh:
```bash
# Find and kill
pkill -f "9router" 2>/dev/null
# Or use Hermes process tools: process(action='kill', session_id='...')

# Start again
9router --no-browser --port 20128 --log --skip-update
```

Wait ~8-10s for the Next.js dashboard to start. Verify with:
```bash
curl -s http://localhost:20128/v1/models | python3 -c "import sys,json;d=json.load(sys.stdin);print(f'{len(d.get(\"data\",[]))} models')"
```

### Verified setup on Termux (Android aarch64)

| Component | Status | Notes |
|:----------|:------:|:------|
| 🟢 **Node.js** | Required | v26 via `pkg install nodejs` |
| 🟢 **better-sqlite3** | Required | `npm install better-sqlite3` in 9router/app dir |
| 🟢 **cli.js patch** | Required | `setInterval` to keep event loop alive |
| 🟢 **DeepSeek API** | ✅ Working | `ds/deepseek-v4-flash` ~2s response |
| 🟢 **NVIDIA API** | ✅ Working | `nvidia/deepseek-ai/deepseek-v4-flash` |
| 🔴 **System tray** | Unsupported on Android | Patch bypasses it |

### Known pitfalls (Termux-specific)

- **better-sqlite3 compile timeout**: The native module can take 3+ minutes on ARM.
  Use `background=true` + `notify_on_complete=true` and wait.
- **Empty /v1/models after adding key**: 9Router only shows models from providers
  you've actually configured. No key = 445 model catalog. With key = only that
  provider's models. This is correct behavior.
- **NVIDIA model name 404**: Not all NVIDIA NIM model names match.
  Verified working: `nvidia/deepseek-ai/deepseek-v4-flash`, `nvidia/minimaxai/minimax-m3`.
  Broken: `nvidia/nemotron-3-ultra-550b-a55b` (404). Use exact names from `GET /v1/models`.
- **Request timeout on first call**: First request after starting 9Router can take
  15-25s (model warm-up). Subsequent calls are ~2s. Increase client timeout when testing.
- **Streaming responses**: 9Router returns `text/event-stream` even with `stream: false`.
  The final JSON block is appended after `[DONE]`. Some parsers need to read until
  the closing `}`.

### Free provider API keys (need registration)

These providers offer free tiers but require signing up for an API key:

| Provider | Sign-up | Models available | How to add | Notes |
|:---------|:--------|:-----------------|:-----------|:------|
| **iFlow** | platform.iflow.cn | Qwen3-235B, DeepSeek-R1, GLM-4.6, Kimi-K2 | 'iflow' provider, key in data.apiKey | 1M context, best free |
| **Xiaomi MiMo** | platform.xiaomimimo.com | MiMo-V2.5-Pro, MiMo-V2.5 | 'xiaomi' provider with base URL | 1M, reasoning, free |
| **NVIDIA NIM** | build.nvidia.com → Settings → API Keys | DeepSeek V4, MiniMax, Kimi, Nemotron | 'nvidia' provider, `baseUrl: https://integrate.api.nvidia.com/v1` | 80+ models free for dev |
| **Cloudflare** | cloudflare.com | Llama, Mistral, Qwen | 'cloudflare-ai' provider | Workers AI free tier |

### NVIDIA provider setup (example)

```python
# Add NVIDIA key to 9Router DB
conn.execute('''INSERT INTO providerConnections 
    (id, provider, authType, name, priority, isActive, data, createdAt, updatedAt)
    VALUES (?,?,?,?,?,?,?,?,?)''',
    (str(uuid.uuid4()), 'nvidia', 'apiKey', 'NVIDIA NIM', 1, 1,
     json.dumps({
         'apiKey': 'nvapi-...',
         'baseUrl': 'https://integrate.api.nvidia.com/v1'
     }),
     now, now))
```

NVIDIA models after adding: `nvidia/deepseek-ai/deepseek-v4-flash`, `nvidia/minimaxai/minimax-m3`, `nvidia/z-ai/glm-5.2`, etc.
Get the full list from `GET /v1/models` after restart.

### Use as Hermes provider

```bash
hermes config set model.provider custom:9router
hermes config set model.base_url http://localhost:20128
hermes config set model.default ds/deepseek-v4-flash
hermes config set model.api_key 9router-free-key
```

**Important:** Restart Hermes for the change to take effect (model config cached at session start).
The current session continues with the old provider; the next session uses 9Router.

### Dashboard web UI

Access at `http://localhost:20128` (needs a browser). On Termux:
open Chrome → `http://192.168.1.72:20128` (use your actual LAN IP).

Useful for managing API keys, viewing logs, monitoring usage.

## Option B: Self-hosted router (scripts/router.py)

The built-in router runs on Termux. Supports Gemini 2.5 Flash + Groq + DeepSeek.
Simpler but fewer features than 9Router. See `scripts/router.py`.

## Option C: OpenRouter direct

Set in Hermes config via `hermes setup` → select OpenRouter → paste API key.
