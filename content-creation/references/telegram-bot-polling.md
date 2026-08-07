# Telegram Bot Polling for Hermes on Restricted VPS

When the VPS only exposes SSH (shared-IP VPS with single port), the Hermes Telegram gateway may hit persistent `polling conflict`. Use a standalone polling script.

## Script: tgbot_poll.py

- Polls Telegram API directly (bypasses Hermes gateway)
- Responds via DeepSeek API
- Handles `/start` command
- Splits long messages (Telegram 4096-char limit)

## Config

```
BOT_TOKEN = bot token
DEEPSEEK_KEY = from .env
ALLOWED_USER = Telegram chat ID
```

## Run

```bash
source /root/hermes_env/bin/activate
nohup python3 /root/tgbot_poll.py > /dev/null 2>&1 &
```

## Pitfalls

- **System prompt REQUIRED** — DeepSeek defaults to Chinese without explicit Vietnamese prompt. Always set:
  ```python
  {"role": "system", "content": "Bạn là Hermes Agent, trợ lý AI thông minh. Trả lời bằng tiếng Việt. Giọng điệu thân thiện, hữu ích."}
  ```
- **Kill old processes first** — `ps aux | grep tgbot` before starting new one
- **Chat ID** — use `getUpdates` API after `/start` to discover
- **`close` + `logOut`** API to force-clear stuck Telegram sessions
- **Webhook trick** to clear polling conflict: `setWebhook?url=https://example.com` then immediately `deleteWebhook?drop_pending_updates=true`
