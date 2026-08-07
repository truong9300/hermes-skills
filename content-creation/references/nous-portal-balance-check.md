# Nous Portal Balance Check

Quick way to check remaining credits from the terminal (no browser needed).

## One-liner

```bash
python3 -c "from agent.account_usage import build_credits_view; v=build_credits_view(); [print(l) for l in v.balance_lines]; print(v.identity_line)"
```

## What it shows

- `Subscription: X% remaining` — free monthly credits (usually $0.10 for Free tier)
- `Top-up credits: $X.XX` — manually added credits
- `Total usable: $X.XX` — actual money available
- `Renews: YYYY-MM-DD` — next billing cycle
- Account email and org name

## Example output

```
📈 Nous credits
Provider: nous (Free)
Subscription: 0% remaining (100% used) • $0.00 of $0.10 left
Subscription credits: $0.00
Top-up credits: $6.12
Total usable: $6.12
Renews: 2026-08-07T02:12:53.000Z
Topping up as user@email.com / org Org Name
```

## When to use

- Before calling `video_generate` to confirm user can afford it
- When user asks "còn bao nhiêu tiền?"
- After a generation to check deduction

## Requirements

- Must be run from within the hermes-agent repo directory (or with hermes-agent in PYTHONPATH)
- Requires Nous Portal auth (logged in via `hermes portal`)
- Works from any Python 3 environment that has hermes packages installed
