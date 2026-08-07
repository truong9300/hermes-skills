# OCI Region ARM Availability Notes (for Vietnam-based users)

## Home Region: Osaka (ap-osaka-1) — Real Experience

- **Over-provisioned home region for SEA users** — extreme competition for ARM slots
- Days/weeks of auto-retry (every 10 min) with 100% "Out of host capacity" is **normal**
- Verified: 500+ retries across multiple days, 0 success
- **Verdict: Do NOT pick Osaka as home region if you want ARM**
- If your account is already locked to Osaka: create a new account in a better region

## Proven Easy Regions (verified by community)

| Region | Code | Capacity | Ping VN | Notes |
|--------|------|:--------:|:-------:|-------|
| **UAE East (Dubai)** | `me-dubai-1` | 🟢 Very Good | ~100ms | Consistently has ARM — best non-US option for SEA |
| **US East (Ashburn)** | `us-ashburn-1` | 🟢 Excellent | ~200ms | Most OCI capacity globally |
| **US West (Phoenix)** | `us-phoenix-1` | 🟢 Good | ~200ms | Good alternative to Ashburn |
| **São Paulo** | `sa-saopaulo-1` | 🟢 Very Good | ~300ms | Almost always has ARM |
| **Milan** | `eu-milan-1` | 🟢 Very Good | ~150ms | Almost always has ARM |
| **Hyderabad** | `ap-hyderabad-1` | 🟢 Good | ~70ms | Often has ARM |

## Hard Regions (AVOID if you want ARM)

| Region | Code | Difficulty | Reason |
|--------|------|:----------:|--------|
| **Osaka** | `ap-osaka-1` | 🔴 Very Hard | Default home region for SEA users; over-subscribed |
| **Singapore** | `ap-singapore-1` | 🔴 Very Hard | Most popular SEA region; zero capacity |
| **Seoul** | `ap-seoul-1` | 🔴 Hard | Very popular |
| **Mumbai** | `ap-mumbai-1` | 🔴 Hard | Contested |
| **Tokyo** | `ap-tokyo-1` | 🔴 Very Hard | Contested |

## Multi-Account Strategy

Since home region is permanent and free tier can't subscribe other regions:

1. **Keep existing account** in Osaka for:
   - The **AMD micro** (E2.1.Micro) — always available from Console
   - Existing VPS that's already running (668MB RAM)

2. **Create new account** in Dubai or US East for:
   - ARM (A1.Flex) — 2 OCPU / 12 GB
   - Use Gmail `+` alias: `youraccount+dubai@gmail.com`
   - Same credit card works

### Gmail+ Trick for Multiple Accounts

```
youraccount+osaka@gmail.com   → Osaka account (existing — hard for ARM)
youraccount+dubai@gmail.com   → Dubai account (easy ARM)
youraccount+useast@gmail.com  → US East (easiest ARM)
```

### Strategy Priority

| Approach | Success Rate | Effort | 
|----------|:-----------:|:------:|
| 1️⃣ Create new account in Dubai | Very High | Low (5 min signup) |
| 2️⃣ Create new account in US East | Very High | Low |
| 3️⃣ Keep retrying in Osaka (current) | Very Low | Already running |
| 4️⃣ Upgrade existing to PAYG + retry | Medium | Medium |

## Alternative: PAYG Upgrade for Priority

If retrying in a hard region and you don't want a new account:
1. Upgrade existing account to **Pay-As-You-Go** (PAYG) in Console
2. Set budget alerts to $0 so you're never charged
3. PAYG accounts get **higher provisioning priority** than free tier
4. ARM becomes much easier to provision
5. You can stay within free tier limits and pay nothing

## Oracle Free Tier 2026 Changes (effective June 2026)

- ARM cut: **4 OCPU / 24GB → 2 OCPU / 12GB** (Always Free)
- AMD micro instances unchanged (2× 1/8 OCPU, 1GB)
- Boot volume unchanged (200GB)
- **Previously provisioned 4/24 instances are NOT affected** — only new creations

## AMD Micro Reality

VM.Standard.E2.1.Micro claims 1GB RAM but actually has **~498MB usable** (the rest consumed by hypervisor/dom0).

This causes severe issues with Oracle Linux 9:
- `dnf` (package manager) needs more RAM than available → system becomes unresponsive
- SSH connections time out during any package install
- Fix: add 1GB swap before running dnf, or use `yum --noplugins`

## Alternative Free VPS Options (if OCI is too contested)

| Service | Free Tier | ARM? | Notes |
|---------|-----------|:----:|-------|
| Google Cloud | $300 credit / 90d | ✅ | Time-limited free trial |
| AWS Free Tier | 750h t2.micro (12mo) | ❌ | Time-limited |
| Azure Free Tier | 750h B1s (12mo) | ❌ | Time-limited |
| Kaggle | GPU T4 x2 (30h/week) | ❌ | Best for AI video gen (LTX 2.3) |
| Hetzner | No free tier | ✅ | Cheapest paid ($3.49/mo for 2 vCPU/4GB) |
| Oracle Cloud | Always Free (above) | ✅ | Best free ARM option — when it works |
