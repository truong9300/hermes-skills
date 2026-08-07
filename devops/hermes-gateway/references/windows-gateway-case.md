# Worked case: user blocked by their own gateway (Windows, Aug 2026)

## Symptom
User (Vietnamese speaker) asked to "cài đặt lại giao tiếp qua telegram" —
reinstall Telegram comms. A bot existed but never replied to the user's messages.

## Evidence trail (in order gathered)

1. `hermes gateway status` → contradictory:
   `✓ Windows login item installed: ...\Startup\Hermes_Gateway.vbs`
   `✗ No gateway process detected`
2. `gateway_state.json` was STALE — claimed `"gateway_state":"running"`,
   `"platforms":{"telegram":{"state":"connected"}}`, pid 19212 — but no such
   process existed. `gateway-exit-diag.log` showed pid 19212 died of
   `asyncio.exceptions.KeyboardInterrupt` (Ctrl+C) minutes earlier.
3. `logs/gateway.log` tail showed a healthy connect sequence:
   - `[Telegram] Auto-discovered Telegram fallback IPs: 149.154.166.110` (normal)
   - `[Telegram] Connected to Telegram (polling mode)` / `✓ telegram connected`
   - `set_my_commands OK` (57 cmds) — normal
   - **THE BUG**: `[Telegram] Blocked unauthorized user 531934044 in chat 531934044`
4. Cross-check of the two config sources:
   - `.env` line: `TELEGRAM_ALLOWED_USERS=8734350774` (stale/wrong value)
   - `config.yaml`: `telegram.allowed_users: 531934044` (correct — the person
     messaging the bot from chat 531934044, i.e. the user's own ID)
5. Adapter source confirmed the precedence:
   `$HERMES_HOME/hermes-agent/plugins/platforms/telegram/adapter.py`
   - ~line 942: `allowed_csv = os.getenv("TELEGRAM_ALLOWED_USERS", "").strip()`
   - ~lines 9856-9859: config.yaml `telegram.allowed_users` is injected into the
     env ONLY when `TELEGRAM_ALLOWED_USERS` is not already set.

## Root cause
Env var takes precedence; the config.yaml value is a fallback. A stale `.env`
value blocked the real user, so the bot "ignored" them.

## Fix
1. `.env`: set `TELEGRAM_ALLOWED_USERS=531934044` (or comma-join old + new IDs
   when multiple users need access).
2. `hermes gateway restart`; verify log shows the connect sequence with NO
   `Blocked unauthorized` line for that ID; user sends a test message.

## Follow-on (user's chosen path)
User opted for a FULL re-setup with a new bot:
@BotFather → `/newbot` → name → username ending in `bot` → token →
update `.env` `TELEGRAM_BOT_TOKEN` + `TELEGRAM_ALLOWED_USERS` → restart →
verify. Optionally `/revoke` the old bot's token.

## Host tooling notes
- `search_files` (rg) intermittently fails with `IO error ... The system cannot
  find the path specified` on MSYS paths under `C:\Users\BAO\AppData\Local\hermes\`
  even though the file exists — fall back to `terminal` + `ls`/`grep`.
- Grepping the whole `hermes-agent/` tree timed out at 60s — always scope to
  `plugins/platforms/<name>/` for adapter-source lookups.
- Telegram plugin lives at `plugins/platforms/telegram/` (not `hermes_plugins/telegram_platform/`).
