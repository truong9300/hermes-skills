---
name: oracle-cloud
description: "Oracle Cloud Infrastructure (OCI) free tier management — ARM VM provisioning, region selection for SE Asia users, OCI SDK scripting, cron-based auto-retry, and cost-free infrastructure setup."
version: 1.1.0
author: Hermes Agent
metadata:
  hermes:
    tags: [oracle, oci, cloud, arm, devops, vps]
    related_skills: []
---

# Oracle Cloud (OCI) Free Tier

## Overview

Oracle Cloud Free Tier offers generous Always Free resources:
- **2× AMD micro instances** (1/8 OCPU, 1GB RAM each)
- **ARM Ampere A1 instances** — 2 OCPU / 12GB RAM total (reduced from 4/24 as of June 2026)
- **200GB boot volume** across all instances
- **10TB outbound data/month**

## ARM Provisioning Strategy

ARM (VM.Standard.A1.Flex) capacity is scarce — especially in popular regions. The proven approach is **retry-based auto-provisioning**.

### Region Selection (from Vietnam)

⚠️ Verified real-world data — community "easy region" lists are often outdated.

| Region | ARM Difficulty | Latency from VN | Notes |
|--------|:------------:|:--------------:|-------|
| **Osaka** | 🔴 Very hard | ~40ms | Over-provisioned home region for SEA; days of retry with 0% success is normal |
| **Singapore** | 🔴 Very hard | ~20ms | Equally contested |
| **Tokyo** | 🔴 Very hard | ~40ms | Also very hard |
| **Seoul** | 🔴 Hard | ~30ms | Contested |
| **Mumbai** | 🔴 Hard | ~60ms | Contested |
| **Chuncheon** | 🟡 Medium | ~35ms | Variable |
| **Hyderabad** | 🟢 Easy | ~70ms | Often has ARM |
| **Milan** | 🟢 Easy | ~150ms | Almost always has ARM |
| **São Paulo** | 🟢 Easy | ~300ms | Almost always has ARM |
| **UAE East (Dubai)** | 🟢 Very Easy | 100+ms | Consistently available |
| **US East (Ashburn)** | 🟢 Very Easy | 200+ms | Best capacity in the world |
| **US West (Phoenix)** | 🟢 Easy | 200+ms | Good capacity |

**Bottom line for SEA users:** don't pick Osaka or Singapore for home region if you want ARM. Make a new account in Dubai, US East, Milan, or São Paulo instead.

### ⚠️ Critical: Home Region is Permanent

Once you sign up, your **home region is fixed**. You cannot change it. If your home region (e.g. Singapore) has no ARM capacity, you must:
1. Upgrade to a paid account to subscribe additional regions, OR
2. Keep retrying in your home region (capacity refreshes multiple times/day)

**🔥 Tip: PAYG upgrade gives ARM provisioning priority.** Free Tier accounts have the lowest ARM capacity priority. If your home region is Osaka/Singapore and retry has been running for days with no success, consider upgrading to PAYG (Pay As You Go) via Console — you stay within free limits, but get higher provisioning priority. No API for this; must be done via the browser at `cloud.oracle.com/?tenant=<cloud_account_name>` → Billing → Upgrade.

Free-tier accounts **cannot subscribe** additional regions.

### Auto-Provision Script

Use `scripts/oracle-arm-provision.py` — a Python script using the OCI SDK:

```bash
# Install OCI SDK
pip install oci

# Single check
python3 scripts/oracle-arm-provision.py

# Wait mode (retry every 60s until successful)
python3 scripts/oracle-arm-provision.py --wait

# Cron mode (exit cleanly, let cron retry)
python3 scripts/oracle-arm-provision.py --cron

# Specify different config
python3 scripts/oracle-arm-provision.py --ocpus 1 --memory 6
```

### Cron Setup

For persistent retry in hard regions (Singapore, Tokyo), run the script via cron every 10-15 minutes:

```bash
# Using hermes cronjob tool
cronjob(action='create', name='Oracle ARM Provision', schedule='*/15 * * * *', 
        script='/path/to/oracle-arm-provision.py --cron', no_agent=True)
```

Or manually:
```bash
crontab -e
# Add: */15 * * * * python3 /path/to/oracle-arm-provision.py --cron
```

### On Success

Script saves instance info to `~/.oracle-arm-info.json`:
```json
{
  "instance_id": "ocid1.instance.oc1...",
  "public_ip": "203.0.113.42",
  "region": "ap-singapore-1",
  "ssh_user": "opc",
  "shape": "VM.Standard.A1.Flex",
  "ocpus": 2,
  "memory_gb": 12
}
```

SSH: `ssh -i ~/.ssh/id_rsa opc@<public_ip>`

## OCI SDK Setup

```bash
pip install oci

# Config file: ~/.oci/config
# [DEFAULT]
# user=ocid1.user.oc1..
# fingerprint=de:d3:...
# tenancy=ocid1.tenancy.oc1..
# region=ap-singapore-1
# key_file=~/.oci/oci_api_key.pem

# Generate API key
openssl genrsa -out ~/.oci/oci_api_key.pem 4096
openssl rsa -pubout -in ~/.oci/oci_api_key.pem -out ~/.oci/oci_api_key_public.pem
# Upload public key in OCI Console → User Settings → API Keys
```

### Multi-Account Profiles

To manage multiple Oracle free-tier accounts (e.g. Singapore + Osaka), use OCI CLI profiles:

```ini
# ~/.oci/config
[DEFAULT]
user=ocid1.user.oc1..sg-account
fingerprint=...
tenancy=ocid1.tenancy.oc1..sg-account
region=ap-singapore-1
key_file=~/.oci/sg_key.pem

[OSAKA]
user=ocid1.user.oc1..osaka-account
fingerprint=...
tenancy=ocid1.tenancy.oc1..osaka-account
region=ap-osaka-1
key_file=~/.oci/osaka_key.pem
```

Usage: `oci --profile OSAKA compute instance list ...`

### Key Config Notes

- The PEM private key needs an extra line with `OCI_API_KEY` at the end (appended by Oracle Console when downloading). Suppress the warning with `SUPPRESS_LABEL_WARNING=True` env var.
- Each account's API key is separate — generate in Console → User Settings → API Keys → Add API Key.

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Out of host capacity` | ARM slot full | Retry later (cron every 15min) |
| `NotAuthenticated` | Wrong region/key | Verify ~/.oci/config region matches home region |
| `InvalidParameter: egressSecurityRules must not be null` | Missing egress rules | Always include egress rule (`protocol="all"`, `destination="0.0.0.0/0"`) |
| `LimitExceeded` | Free tier quota used up | Check existing instances in Console |
| 400 on region subscribe | Free tier cannot add regions | Only paid accounts can subscribe extra regions |
| `TooManyRequests` (429) | Rate limited | Sleep 60s and retry |
| `Connection refused` on SSH | Instance still booting or OCI firewall blocking | Wait 60-90s, check NSG ingress rules for port 22 |

## Multi-Account Verification (July 2026)

Three Oracle Cloud accounts verified across SEA regions — ALL "Out of host capacity" for both ARM and AMD free tier:

| Account | Region | ARM (A1.Flex) | AMD (E2.1.Micro) |
|---------|--------|:---:|:---:|
| truong93003 | Osaka | ❌ | ❌ |
| truong93006 | Mumbai | ❌ | ❌ |
| truong9300 | Singapore | ❌ | ❌ |

All have only **1 AD** each, so cannot try alternate availability domains. This confirms that SEA regions (Osaka, Singapore, Seoul, Mumbai, Tokyo) are consistently over-provisioned. The retry script approach is the only viable strategy for these regions.

### TooManyRequests (429) Error

When the OCI CLI is called too frequently (e.g. multiple `instance launch` attempts in quick succession), the API returns HTTP 429:
```
"code": "TooManyRequests",
"message": "Too many requests for the user"
```
**Fix:** Wait 60+ seconds between retry attempts. The retry script should already handle this with its sleep interval.

## Hermes Installation on AMD Micro (512MB RAM)

The AMD micro shape (VM.Standard.E2.1.Micro) has only ~498MB usable RAM. Hermes requires Python ≥3.11, but Oracle Linux comes with Python 3.9. `dnf install` causes OOM. **Fix:** Install Hermes via Miniconda:

```bash
# Step 1: Download Miniconda
cd /tmp
curl -sL -o miniconda.sh 'https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh'

# Step 2: Install (no prompts)
bash miniconda.sh -b -p /home/opc/miniconda3

# Step 3: Accept ToS (conda 26.x requires this)
export PATH=/home/opc/miniconda3/bin:$PATH
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

# Step 4: Create environment with Python 3.12
conda create -n hermes python=3.12 -y

# Step 5: Install Hermes
conda run -n hermes pip install hermes-agent

# Step 6: Verify
conda run -n hermes hermes --version
# Hermes Agent v0.19.0 (Python 3.12.13)
```

**Why Miniconda works where dnf fails:**
- Miniconda download is a single ~189MB file (no package resolution RAM spike)
- Conda creates isolated environments without system package manager overhead
- Python 3.12+ is available via conda even on Oracle Linux 9 (which ships Python 3.9)
- Peak RAM during conda install: ~300MB (vs dnf which can spike to 500MB+ and get OOM-killed)

**Usage (run Hermes from conda env):**
```bash
export PATH=/home/opc/miniconda3/envs/hermes/bin:$PATH
hermes status
```

## AMD Micro Instance Pitfalls

The AMD micro (VM.Standard.E2.1.Micro) is always available but has severe limitations:

### ⚠️ Real RAM: ~498MB (not 1GB)

The advertised "1GB" is actually **498MB usable** after Oracle's hypervisor overhead. This causes:
- **Oracle Linux 9's `dnf` cannot run** — it uses too much memory, causes SSH to time out during package downloads
- `cloud-init` with `dnf install` will lock the system for 5+ minutes
- SSH becomes **unresponsive during any package management**

### Workarounds for Package Installation

1. **Add swap first**, then run dnf:
   ```bash
   sudo fallocate -l 1G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

2. **Use `yum --noplugins`** instead of `dnf` (lighter, fewer plugins):
   ```bash
   sudo yum install -y git --noplugins
   ```

3. **Use static binaries** instead of system packages:
   - Download pre-compiled executables via `curl` directly
   - Use `uv` (Hermes-managed) instead of system Python

4. **Use cloud-init `runcmd`** to add swap before any package installs — this ensures the instance boots with swap enabled before dnf runs.

### Multi-Account Strategy (Create New Account)

Since free tier accounts are locked to their home region, the only way to try a different region is to create a new account:

1. Use **Gmail +** trick: `youraccount+oracle1@gmail.com` (delivers to same inbox)
2. Choose a **proven home region** with good ARM capacity: **UAE East (Dubai)**, **US East (Ashburn)**, **Milan**, or **São Paulo**
3. ❌ Do NOT pick Osaka, Singapore, Seoul, or Mumbai — capacity is always exhausted
4. Same credit card works across multiple Oracle accounts
5. Each account gets its own free tier + $300 credit
6. Manage via OCI CLI profiles (see Multi-Account Profiles above)
7. ARM instance in an easy region (Dubai, US East) is much more likely to provision immediately

## OCI CLI Networking Commands

Once authenticated (with the correct profile), common networking tasks:

```bash
# Add SSH ingress rule to NSG
PROFILE=OSAKA
NSG_ID=<nsg-ocid>
oci --profile $PROFILE network nsg rules add \
  --nsg-id $NSG_ID \
  --security-rules '[{"source":"0.0.0.0/0","protocol":"6","description":"SSH","tcpOptions":{"destinationPortRange":{"min":22,"max":22}},"isStateless":false,"direction":"INGRESS"}]'

# Create ephemeral public IP for a private IP
PRIVATE_IP_ID=<private-ip-ocid>
oci --profile $PROFILE network public-ip create \
  --compartment-id $TENANCY_OCID \
  --lifetime EPHEMERAL \
  --private-ip-id $PRIVATE_IP_ID

# List VNICs for an instance
oci --profile $PROFILE compute instance list-vnics \
  --instance-id $INSTANCE_OCID --all

# Create instance with public IP
oci --profile $PROFILE compute instance launch \
  --availability-domain "${AD}" \
  --display-name "my-vm" \
  --shape "VM.Standard.E2.1.Micro" \
  --subnet-id $SUBNET_OCID \
  --assign-public-ip true \
  --image-id $IMAGE_OCID \
  --ssh-authorized-keys-file ~/.ssh/key.pub
```

## Hermes Cron with no_agent Scripts

When using `cronjob(no_agent=True, script=...)`:

- If `script` is a path like `python3 /path/to/script.py --cron`, it resolves **relative to `~/.hermes/scripts/`** — so it looks for `~/.hermes/scripts/python3 /path/to/script.py --cron` which fails.
- Fix: Create a wrapper shell script in `~/.hermes/scripts/` and reference just its filename:
  ```bash
  # ~/.hermes/scripts/oracle-cron.sh
  #!/bin/bash
  exec python3 /path/to/real/script.py --cron
  ```
  ```python
  cronjob(action='create', script='oracle-cron.sh', no_agent=True)
  ```
- For `no_agent=True`, exit code 0 means "no output" (silent tick), exit code 1+ triggers an error delivery. Design cron scripts to exit 0 for expected empty results (e.g. "no capacity yet" is not an error).

## Free Tier Limits (June 2026+)

- ARM: **2 OCPU / 12 GB** total (was 4/24 before June 2026)
- AMD: 2 micro instances (1/8 OCPU, 1GB each)
- Boot volume: 200GB total (min 50GB per instance)
- Object storage: 10GB
- Data egress: 10TB/month

## Reference Files

| File | Content |
|------|---------|
| `references/region-availability.md` | Detailed region availability notes for SEA users |
