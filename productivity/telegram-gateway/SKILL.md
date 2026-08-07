---
name: telegram-gateway
description: Set up, diagnose, and fix Telegram gateway issues in Hermes Agent — connection drops, silent replies, authorization blocks, and common Telegram bot API pitfalls.
version: 1.0.0
author: Hermes Agent (agent-created)
platforms: [linux, macos, android]
metadata:
  hermes:
    tags: [telegram, gateway, messaging, troubleshooting, bot]
---

# Telegram Gateway

Hermes Agent connects to Telegram via the gateway platform adapter (`hermes_plugins.telegram_platform.adapter`) using long-polling. This skill covers setup and common failure patterns.

## Quick Verification

```bash
hermes status | grep Telegram
# Expected: Telegram ✓ configured (home: <chat_id>)
hermes gateway status
# Expected: ✓ Gateway is running
```

## Check Live Logs

```bash
grep -i "telegram\|error\|fail\|unauthorized\|forbidden" ~/.hermes/logs/gateway.log | tail -20
```

## Common Failure Patterns

### 1. "Blocked unauthorized user" — all incoming messages ignored

**Symptom:** Bot is connected (logs show "Connected to Telegram") but user's messages are silently ignored. Logs show:
```
WARNING […]: Blocked unauthorized user <ID> in chat <ID>
```

**Cause:** Config has `telegram.allowed_users` or `telegram.allow_from` set to a user ID that doesn't match the sender.

**Fix:** Remove `allowed_users` and `allow_from` from the config **entirely**. Setting them to empty string `""` or `''` does NOT open access — the gateway interprets an empty non-null value as "no matches" and blocks everyone.

```bash
# WRONG — empty string still blocks everyone:
hermes config set telegram.allowed_users ""       # creates empty-key entries

# CORRECT — remove the lines from config.yaml:
sed -i '/^  allowed_users:/d; /^  allow_from:/d' ~/.hermes/config.yaml
```

Alternatively, use `hermes config edit` to open the file and delete the lines manually. You can also remove `TELEGRAM_ALLOWED_USERS` from `.env` if present.

Then restart gateway (see below).

**Verification:** After restart, check `grep -A2 "^telegram:" ~/.hermes/config.yaml` — the `telegram:` block should have **no child keys** (or be `telegram: {}`).

### 2. "Forbidden: the bot can't send messages to the bot"

**Symptom:** Gateway connects, processes something, then immediately drops with:
```
ERROR […]: Failed to send Telegram message: Forbidden: the bot can't send messages to the bot
```

**Root cause:** `allowed_users` (or `allow_from`) is set to another Telegram **bot's** user ID (not a human user). Telegram API does not allow bots to message other bots. The adapter tries to reply, Telegram rejects it, and the adapter disconnects.

**Fix:** Same as #1 — remove the restriction by deleting the lines from config.yaml (not setting to empty string):
```bash
sed -i '/^  allowed_users:/d; /^  allow_from:/d' ~/.hermes/config.yaml
```

**Verification:** After restart, send a message from Telegram. The log should show no "Forbidden" errors.

### 3. "Failed to send Telegram message: Forbidden" — bot blocked by user

**Symptom:** Specific user can't receive messages. Log shows "Forbidden" without "the bot can't send messages to the bot" qualifier.

**Cause:** The user has blocked the bot on Telegram. The bot can't initiate conversations to users who have blocked it. The user must unblock and re-message the bot first.

**Fix:** Ask the user to unblock the bot in Telegram and send `/start`.

### 4. Permission scope — bot not receiving messages

**Symptom:** Bot connects but only responds to `/commands`, not free text.

**Cause:** Bot privacy mode in a group. For group chats, the bot needs to be made group admin, or the user should `/setprivacy` with BotFather to disable privacy mode.

### 5. Polling vs Webhook conflict

**Symptom:** Connection fails on startup.
```
WARNING […]: Connecting to Telegram (attempt 1/8)…
```

**Cause:** Another service (or another Hermes instance) already set a webhook URL. Telegram will deliver to the webhook instead of the polling client.

**Fix:** Clear the webhook manually:
```bash
curl -X POST "https://api.telegram.org/bot<TOKEN>/deleteWebhook?drop_pending_updates=true"
```
Then restart the gateway.

## Restarting the Gateway

**From outside Hermes TUI** (e.g. a separate terminal / Termux window):
```bash
hermes gateway restart
```

**On Android / Termux** — you CANNOT restart the gateway from inside the Hermes TUI session because the TUI is a child process of the gateway. Killing the gateway kills the TUI. Always use a **separate Termux window/tab**.

**Fallback (manual):**
```bash
kill -TERM $(pgrep -f "hermes.*gateway" | head -1)
hermes gateway run &
```

## Config Reference

Key Telegram settings in `~/.hermes/config.yaml` and `~/.hermes/.env`:

| Key / Env Var | Purpose | Pitfall |
|-----|---------|---------|
| `telegram.allowed_users` / `TELEGRAM_ALLOWED_USERS` | Comma-separated user IDs allowed to chat | Empty string `''` blocks everyone — **remove key entirely** to allow all |
| `telegram.allow_from` / `TELEGRAM_ALLOW_FROM` | Comma-separated group/channel IDs where bot responds | Same as above — remove key entirely to allow all |
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather | Required; should be a human token, not another bot's |
| `TELEGRAM_HOME_CHANNEL` | Default delivery chat ID | Must be a user or group ID the bot can message |
| `HERMES_TELEGRAM_DISABLE_FALLBACK_IPS` | Set `=1` to skip fallback IP discovery | Common on Android/Termux where fallback DNS fails |
| `platform_toolsets.telegram` | Which Hermes toolsets to expose on Telegram | Changes take effect on `/reset`

## Verification Steps

After any fix:
1. Restart gateway (from separate shell on Android Termux)
2. Verify the config has the right state:
   ```bash
   # Check config — allowed_users key should be absent or telegram: {}
   grep -A2 "^telegram:" ~/.hermes/config.yaml

   # Check .env — no stale TELEGRAM_ALLOWED_USERS lines
   grep -i allowed_user ~/.hermes/.env

   # Check gateway platform state
   python3 -c "import json; d=json.load(open('$HOME/.hermes/gateway_state.json')); print(d['platforms']['telegram']['state'])"
   ```
3. Send a message from Telegram to the bot
4. Check gateway logs for incoming message processing:
   ```bash
   tail -20 ~/.hermes/logs/gateway.log | grep -i "telegram\|unauthorized\|blocked"
   ```
5. Confirm the bot replies

## Pitfalls

### Empty string `''` is not "allow all"

Setting `telegram.allowed_users: ''` in YAML or `TELEGRAM_ALLOWED_USERS=` in .env creates an empty but non-null value. The gateway interprets this as "allow users matching the empty string" and blocks everyone. To actually allow everyone, **remove the key entirely** or set it to `null`.

### Duplicate env vars in .env

If `.env` has multiple `TELEGRAM_ALLOWED_USERS` lines, the **last one wins** (standard .env parsing). Remove all unwanted lines — don't rely on ordering for "merge" behavior.

### Gateway restart on Android Termux

Cannot restart the gateway from inside the Hermes TUI session. Use a **separate Termux shell tab/window**:
```bash
hermes gateway restart
```
Android may also stop background jobs when Termux is suspended. Consider `termux-wake-lock` for long-running gateway uptime.