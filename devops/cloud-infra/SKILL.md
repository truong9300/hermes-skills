---
name: cloud-infra
description: "Cloud infrastructure provisioning and management — Oracle Cloud free tier ARM instances, VCN setup, auto-provision scripts, and service setup (ComfyUI, LTX, reverse proxy)."
version: 1.0.0
author: Hermes Agent
---

# Cloud Infrastructure

Umbrella for provisioning and managing cloud VPS instances on free/cheap tiers.

## Child Skills

*(none yet)*

## Reference Files

| File | Content |
|------|---------|
| `references/oracle-arm-tips.md` | Oracle free tier ARM provisioning strategy: region selection, timing, config |

## Scripts

| File | Content |
|------|---------|
| `scripts/oracle-arm-provision.py` | Auto-provision script (OCI Python SDK): check ARM capacity, create VCN/subnet, launch A1.Flex instance. Cron-ready. Exits 0 always in --cron mode. |

---

## Oracle Cloud Free Tier

### Free Tier Limits (as of June 2026)

| Resource | Limit |
|----------|-------|
| ARM Ampere A1 | **2 OCPU / 12 GB RAM total** (was 4/24 before June 2026) across all ARM instances |
| AMD x86 Micro (E2.1.Micro) | 2 instances (1/8 OCPU, 1 GB each) — always available in Console |
| Boot volume | 200 GB total (min 50 GB per instance) |
| Storage | 10 GB object, 10 GB archive |
| Outbound data | 10 TB/month |

- **AMD E2.1.Micro** needs no retry — create directly from Console. ⚠️ Advertised as 1GB RAM but only **~498MB usable**. **ARM A1.Flex** is the prize.

### ⚠️ AMD Micro RAM Reality

VM.Standard.E2.1.Micro claims 1GB RAM but only has **~498MB usable** (dom0/hypervisor overhead). This causes:
- **Oracle Linux 9's `dnf` cannot run** — consumes too much RAM, system becomes unresponsive, SSH times out
- Add **1GB swap** before running any dnf/yum command:
  ```bash
  sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  ```
- Use `yum --noplugins` (lighter than dnf) for package installs
- Best alternative: use static binaries (curl-downloaded) instead of system packages

### ⚠️ Home Region is Permanent

The home region selected at signup **cannot be changed**. Free-tier accounts **cannot subscribe** additional regions. This is the single biggest obstacle: if your home region has no ARM capacity, you are stuck retrying it forever or creating a new account.

### Multi-Account Strategy (Proven Solution)

Since free tier locks you to one home region per account, create multiple accounts:

```yaml
Account 1: user+osaka@gmail.com     → Osaka (HARD — don't choose this for ARM)
Account 2: user+dubai@gmail.com     → UAE East / Dubai (ARM ✅ — easy)
Account 3: user+useast@gmail.com    → US East / Ashburn (ARM ✅ — easiest)
```

Gmail `+` aliases deliver to the same inbox. Oracle accepts the same credit card.

### Region ARM Capacity (from Vietnam)

⚠️ **Corrected ratings based on real-world retry data, not community reputation.**

| Region | ARM diff. | Ping VN | Notes |
|--------|:---------:|:-------:|-------|
| **Osaka** | 🔴 Very hard | 40ms | Over-subscribed SEA region; days of retry = 0% success |
| **Singapore** | 🔴 Very hard | 20ms | Almost never has ARM |
| **Tokyo** | 🔴 Very hard | 40ms | Contested |
| **Seoul** | 🔴 Hard | 30ms | Contested |
| **Mumbai** | 🔴 Hard | 60ms | Contested |
| **Chuncheon** | 🟡 Medium | 35ms | Variable |
| **Hyderabad** | 🟢 Easy | 70ms | Often has ARM |
| **Milan** | 🟢 Easy | 150ms | Almost always has ARM |
| **São Paulo** | 🟢 Easy | 300ms | Almost always has ARM |
| **UAE East (Dubai)** | 🟢 Very Easy | 100+ms | Best non-US option for SEA users |
| **US East (Ashburn)** | 🟢 Very Easy | 200+ms | Best ARM capacity globally |
| **US West (Phoenix)** | 🟢 Easy | 200+ms | Good backup |

### ARM Capacity Strategy

**Recommended setup:**
1. Create a new Oracle account with home region in **Dubai** or **US East** (proven ARM availability)
2. Create the ARM instance from Console immediately (Dubai/US East usually has capacity)
3. ❌ Do NOT use Osaka or Chuncheon as home region if you want ARM
4. If Console says "out of capacity", run the auto-provision script via cron
5. Best times: 1-3 AM local time (Oracle refresh window)
6. Try smaller config (1 OCPU / 6 GB) to increase odds

### Instance Creation Workflow

1. **Create instance**: Console → Compute → Instances → Create instance
   - AMD micro: x86 tab → `VM.Standard.E2.1.Micro` — instant, always available
   - ARM A1.Flex: Arm tab → `VM.Standard.A1.Flex`, set OCPU+Memory — may fail if no capacity
2. **SSH key**: if Oracle Console generates it, **download the private key immediately** (only shown once; no way to retrieve it later)
3. **Public IP**: NOT automatic! Must assign manually:
   - Instance → Resources → Attached VNICs → click VNIC → IP Addresses → Create Public IP → Ephemeral
4. **SSH in**: `chmod 600 ~/.ssh/KEY && ssh -i ~/.ssh/KEY opc@<public-ip>`

### Prerequisites for Auto-Provision Script

The auto-provision script uses the OCI Python SDK. It works from **any machine** (Termux, Linux VPS, Windows) as long as you have OCI SDK + the API key of your Oracle account.

```bash
pip install oci

# Create OCI config — each account needs its own config/API key:
# ~/.oci/config
[DEFAULT]
user=ocid1.user.oc1..
fingerprint=de:d3:...
tenancy=ocid1.tenancy.oc1..
region=ap-singapore-1     # ← MUST match the account's home region
key_file=~/.oci/oci_api_key.pem

# Generate API key pair
openssl genrsa -out ~/.oci/oci_api_key.pem 4096
openssl rsa -pubout -in ~/.oci/oci_api_key.pem -out ~/.oci/oci_api_key_public.pem
# Upload ~/.oci/oci_api_key_public.pem in OCI Console → User Settings → API Keys
```

For multiple Oracle accounts, use `--profile` in OCI CLI with separate config sections:
```ini
[OSAKA]
user=ocid1.user.oc1..osaka_user
fingerprint=...
tenancy=ocid1.tenancy.oc1..osaka_tenancy
region=ap-osaka-1
key_file=~/.oci/osaka_api_key.pem
```

### Auto-Provision Script

```bash
# Check capacity
python3 scripts/oracle-arm-provision.py --list-regions

# Single pass
python3 scripts/oracle-arm-provision.py

# Cron mode (silent, always exits 0)
python3 scripts/oracle-arm-provision.py --cron

# Wait mode (retry every 60s)
python3 scripts/oracle-arm-provision.py --wait

# Custom config
python3 scripts/oracle-arm-provision.py --ocpus 1 --memory 6 --name my-arm-vm
```

### Cron Setup (no_agent mode)

Create a wrapper script under `~/.hermes/scripts/`:
```bash
#!/bin/bash
exec python3 /path/to/oracle-arm-provision.py --cron
```

Then create cron job. The `script` field is relative to `~/.hermes/scripts/`:
```
cronjob action=create name="Oracle ARM Provision" schedule="*/15 * * * *" script=wrapper.sh no_agent=True prompt="Create ARM instance"
```

The script exits 0 on both success AND "out of capacity" (so cron stays silent). When an instance IS created, stdout includes success info with public IP.

**Important**: `no_agent=True` means the `script` path must be a single file; you cannot pass inline arguments like `script="python3 foo.py --cron"`. Always create a `.sh` wrapper if you need arguments.

### Notes on Singapore (home region)

- ⚠️ Singapore is the HARDEST region to get ARM on OCI free tier
- Shape `VM.Standard.A1.Flex` is listed as supported but actual host capacity is almost always exhausted
- Strategy: Keep the cron running 24/7 — capacity refreshes unpredictably
- **Best workaround**: Create a new account with home region in Osaka or Chuncheon (see Multi-Account Strategy above). This is faster and more reliable than retrying Singapore indefinitely.
