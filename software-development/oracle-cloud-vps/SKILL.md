---
name: oracle-cloud-vps
description: "Oracle Cloud Free Tier VPS — Provision ARM/AMD instances, install Hermes on low-RAM, automate with OCI CLI/SDK."
tags: [oracle, cloud, vps, free-tier, arm, oci, hermes-install]
---

# Oracle Cloud Free Tier VPS

Provision, automate, and manage Always-Free Oracle Cloud instances. Includes:
- ARM (A1.Flex) auto-provisioning script
- Hermes Agent installation on 1GB RAM micro instances
- Multi-account OCI CLI setup for different home regions

## Free Tier Limits (June 2026+)

| Resource | Limit |
|----------|-------|
| ARM A1.Flex | 2 OCPU / 12 GB total (was 4/24 pre-June 2026) |
| AMD E2.1.Micro | 2 instances, 1 OCPU / 1 GB each |
| Boot volume | 200 GB total |
| Home region | **Cannot change** after signup |

**Always-Free instances only work in the home region.** You cannot subscribe to other regions for free-tier compute.

## ARM Capacity Strategy

Singapore (ap-singapore-1) is the hardest region to get ARM. Better regions for new accounts:
- **Osaka** (ap-osaka-1) — good ping from VN, moderate capacity
- **Chuncheon** (ap-chuncheon-1) — good ping, less competition
- **Milan** (eu-milan-1) — often has capacity

**Workaround for hard regions:**
1. Reduce to 1 OCPU / 6 GB (easier to get a slot)
2. Retry during Oracle off-peak hours (1-3 AM local time)
3. Use the auto-provision script (see `references/oracle-arm-provision.md`)

## Low-RAM Hermes Installation

Oracle AMD micro instances (1 OCPU / 1 GB) are too weak for:
- Oracle Linux 9 `dnf` (memory thrashing)
- The full Hermes install script (downloads Node.js)

**Recommended stack: Oracle Linux 7.9 + uv + pip**

```bash
# 1. Create swap first (essential!)
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile

# 2. Install git via direct RPM (avoids yum/dnf metadata)
curl -sLo /tmp/git.rpm 'https://yum.oracle.com/repo/OracleLinux/OL7/latest/x86_64/getPackage/git-1.8.3.1-25.el7_9.x86_64.rpm'
sudo rpm -ivh /tmp/git.rpm

# 3. Install Hermes via uv (lightweight — no Node.js download)
curl -fsSL https://astral.sh/uv/install.sh | bash
source $HOME/.local/bin/env
uv python install 3.11
uv venv --python 3.11 ~/hermes-env
source ~/hermes-env/bin/activate
uv pip install hermes-agent
```

Add `source ~/hermes-env/bin/activate` to `.bashrc` for persistence.

## OCI CLI Multi-Account Setup

When you have multiple Oracle Cloud accounts (different home regions), use config file profiles:

```ini
# ~/.oci/config
[DEFAULT]
user=ocid1.user.oc1..xxxxx
fingerprint=xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx
tenancy=ocid1.tenancy.oc1..xxxxx
region=ap-singapore-1
key_file=~/.oci/oci_api_key.pem

[OSAKA]
user=ocid1.user.oc1..yyyyy
fingerprint=yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy:yy
tenancy=ocid1.tenancy.oc1..yyyyy
region=ap-osaka-1
key_file=~/.oci/osaka_key.pem
```

Usage: `oci --profile OSAKA compute instance list ...`

## Pitfalls

- **JMESPath queries with `state==`RUNNING`` may return empty** on some OCI CLI versions. Use `--output json` and pipe to Python instead: `oci ... --all 2>&1 | python3 -c "import json,sys; d=json.load(sys.stdin); [print(i['id']) for i in d['data'] if i.get('lifecycle-state')=='RUNNING']"`
- **OL9 dnf is too heavy for 1GB RAM.** Always use OL7 for micro instances, or add swap before running dnf.
- **The Hermes install script downloads Node.js** which causes swap thrashing on 1GB instances. Use `uv pip install hermes-agent` instead.
- **Cannot delete boot volume after terminating instance** on free tier without upgrading to PAYG first (boot volumes stay in TERMINATED state consuming your 200GB quota).
