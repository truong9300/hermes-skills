---
name: hermes-gateway
description: "Use when Hermes gateway/bot is silent or users blocked."
version: 1.0.0
author: Hermes Agent (curator)
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [hermes, gateway, telegram, messaging, troubleshooting, setup]
    related_skills: [hermes-agent]
---

# Hermes Messaging Gateway (setup & troubleshooting)

Class-level guide for operating the Hermes messaging gateway: diagnostics, bot
re-setup, restart flows. Companion to the bundled `hermes-agent` skill (the hub
for general Hermes config) — this one carries gateway-specific pitfalls found in
the field. Load `hermes-agent` too when the task is broader than the gateway.

## Key paths (Windows; $HERMES_HOME = %LOCALAPPDATA%\hermes by default)

- Config: `$HERMES_HOME/config.yaml` — settings ONLY. Never hand-edit; use `hermes config set KEY VAL`.
- Secrets: `$HERMES_HOME/.env` — tokens ONLY (TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_USERS, ...).
- Logs: `$HERMES_HOME/logs/gateway.log` (main runtime), `gateway-exit-diag.log`
  (start/exit records + stack traces), `gateway-starts.log` (epoch timestamps).
- State: `$HERMES_HOME/gateway_state.json` — CAN BE STALE: may say `"running"`
  with a dead PID. Trust `hermes gateway status` + log timestamps over it.
- Windows startup item: `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Hermes_Gateway.vbs`

## Commands

- `hermes gateway status` — is a gateway process actually running?
- `hermes gateway setup` — interactive platform config (no flags; needs user input for tokens)
- `hermes gateway start|stop|restart` — control the installed service/login item
- `hermes gateway run` — foreground (WSL/Docker/Termux); `run --replace` replaces an existing instance
- `hermes gateway list` — all profiles + gateway status

## Diagnostic ladder: "bot not responding"

1. `hermes gateway status`. If no process detected, the bot obviously can't
   reply — check logs for why it died (Ctrl+C / KeyboardInterrupt in
   `gateway-exit-diag.log` is the usual Windows cause).
2. Tail `logs/gateway.log` for the connect sequence: `Connected to Telegram
   (polling mode)` + `✓ telegram connected` = healthy. Errors → investigate.
3. **Blocked-user symptom**: `[Telegram] Blocked unauthorized user <ID> in chat
   <ID>` — the messenger's ID is not in the allowed list. This is the #1
   "bot ignores me" cause.
4. **Config precedence pitfall (root cause seen in the field)**: the Telegram
   adapter reads `TELEGRAM_ALLOWED_USERS` from `.env` FIRST and only falls back
   to `config.yaml` `telegram.allowed_users` when the env var is ABSENT
   (plugins/platforms/telegram/adapter.py ~line 942 read; ~9856 fallback). A
   stale `.env` value silently overrides a correct config.yaml value → your own
   ID gets blocked. FIX: edit `.env` (comma-separate multiple IDs).
5. Keep `.env` and `config.yaml` allowed-users in sync — both are consulted
   (config.yaml value is injected into env at startup only when env is unset).
6. After any change: `hermes gateway restart`, then verify in the log:
   `Connected to Telegram (polling mode)` and NO `Blocked unauthorized` for the
   user's ID. Have the user send a test message.

## Re-setup flow (new bot token)

1. User creates the bot: Telegram → @BotFather → `/newbot` → name → username
   ending in `bot` → token `123456789:AA...`.
2. Update `.env`: `TELEGRAM_BOT_TOKEN=<new token>`,
   `TELEGRAM_ALLOWED_USERS=<user id>` (fix stale values while you're in there),
   optionally `TELEGRAM_HOME_CHANNEL`.
3. `hermes gateway restart`; verify connect in log; user sends test message.
4. Optional: user revokes the old bot's token via @BotFather `/revoke`.

## Normal log lines — do NOT chase these

- `set_my_commands OK` (57 cmds), `Channel directory built: 0 target(s)`,
  `kanban dispatcher: embedded in gateway`
- On shutdown: `Failed to send Telegram message: Forbidden: the bot can't send
  messages to the bot` — benign (bot notifying itself)
- `Auto-discovered Telegram fallback IPs: ...` — fallback IP discovery, normal

## Pitfalls

- `gateway_state.json` lies after unclean exits (Ctrl+C) — never trust it over `hermes gateway status`.
- `.env` wins over `config.yaml` for `TELEGRAM_ALLOWED_USERS` — check BOTH when a user is blocked.
- Bot tokens are secrets: never echo them back in full; redact in output.
- `hermes gateway setup` is interactive-only (no flags) — for scripted changes,
  edit `.env` + restart instead of driving the wizard.
- Never hand-edit `config.yaml` (hard invariant — use `hermes config set`);
  `.env` edits are fine since it holds secrets only.
- On this host, `search_files`/rg can fail with MSYS path IO errors inside
  `$HERMES_HOME`; `terminal` + `ls`/`grep` works. Scope greps to
  `plugins/platforms/<name>/` — tree-wide greps time out (60s).

## Reference

- `references/windows-gateway-case.md` — worked example: blocked-user diagnosis
  + new-bot re-setup (2026-08), exact log lines and adapter line numbers.
