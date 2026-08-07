---
name: oracle-cloud-free-tier
description: "Oracle Cloud free tier VPS provisioning — ARM/AMD always-free instances, home region strategy, capacity-waiting scripts, OCI CLI setup, public IP assignment, NSG/firewall rules, and SSH configuration."
version: 1.1.0
author: Hermes Agent
---

# Oracle Cloud Free Tier VPS

Oracle Cloud offers the most generous always-free tier: **2 ARM OCPU / 12 GB RAM** (as of July 2026, reduced from 4/24) plus **2 AMD micro instances** (1 OCPU / 1 GB each) with 200 GB total block storage.

## 🔑 Key Constraints

### Home Region is Permanent

- Selected at signup, **cannot be changed**
- Always-free ARM instances **only work in home region**
- Free tier accounts **cannot subscribe to other regions** for free resources
- To get ARM in a different region, create a **new account** with that home region

### ARM Capacity is Scarce

Nearly all regions are "Out of host capacity" for ARM at peak times. Strategy:

1. **Pick an easy home region at signup:** US East (Ashburn), US West (Phoenix), UAE East (Dubai), São Paulo, Hyderabad, or Milan — these have the best capacity
2. **AVOID these regions:** Osaka, Singapore, Seoul, Mumbai, Tokyo are always contested (days/weeks of retrying is normal)
3. **Try smaller configs first:** 1 OCPU / 6 GB (easier to get than 2/12)
4. **Retry persistently:** capacity refreshes unpredictably (hours to days)
5. **Retry at odd hours:** early morning UTC (Oracle's capacity window)
6. **If stuck in a hard region (Osaka, Singapore, etc.), create a new account** in Dubai or US East — much higher success rate

**⚠️ Confirmed hard region: Osaka (AP-OSAKA-1).** Both ARM attempts via CLI and Python SDK returned `"Out of host capacity"` on July 2026. The retry script approach is unlikely to succeed here — create a new account in an easy region instead.

**⚠️ TooManyRequests (429) rate limiting.** After several failed launch attempts in quick succession, the OCI API returns:
```json
{"code": "TooManyRequests", "message": "Too many requests for the user"}
```
Back off 60+ seconds before retrying. For sustained retry loops, add `time.sleep(60)` between attempts.

### Free Tier Limits (July 2026)

| Resource | Limit | Details |
|----------|-------|---------|
| ARM (A1.Flex) | 2 OCPU / 12 GB total | Spread across 1-2 instances |
| AMD (E2.1.Micro) | 2 instances | 1 OCPU / 1 GB each |
| Boot volume | 200 GB total | Min 50 GB per instance |
| Outbound data | 10 TB/month | Free |
| Inbound data | Unlimited | Free |

## 📋 Account Creation

1. Go to [signup.cloud.oracle.com](https://signup.cloud.oracle.com)
2. Use any email (Gmail `+` aliases work: `you+arm@gmail.com`)
3. One credit card supports multiple accounts
4. **Choose home region carefully** — see Home Region Tiers below

### Home Region Tiers (ARM availability)

⚠️ **Reality vs reputation:** Community "easy region" lists are often outdated. Verified real-world data below.

| Tier | Regions | ARM chance | Ping from VN | Note |
|------|---------|:----------:|:------------:|------|
| 🟢 Easy | US East (Ashburn), US West (Phoenix), UAE East (Dubai), São Paulo, Hyderabad, Milan | Good | 40-300ms | Consistently reports success |
| 🟡 Medium | Chuncheon, London, Frankfurt | Moderate | 35-150ms | Variable, try off-peak |
| 🔴 Hard | **Osaka**, **Singapore**, **Seoul**, **Mumbai**, **Tokyo** | Very Low | 20-50ms | Days of retry with no success is normal |

**⚠️ Home region dropdown does NOT show all Oracle regions.** For accounts signing up from Vietnam, the Home Region dropdown omits South Korea (Seoul/Chuncheon), Japan (Tokyo, but Osaka is listed), Taiwan, Philippines, and several other Asian regions. This is an Oracle signup restriction, not a capacity issue. To get Seoul/Tokyo as home region, the user must create a second Oracle account under a different country or use a VPN during signup.

**If your account's home region is 🔴 Osaka or Singapore:** the auto-retry script will likely never succeed. Your best option is to create a new account in a 🟢 Easy region.

### Create ARM Instance (via Console)

1. ☰ Menu → Compute → Instances → Create Instance
2. Name: `arm-free`
3. Image: Oracle Linux 9 or 10 (ARM)
4. Shape → Change Shape → **Arm** tab → **VM.Standard.A1.Flex**
5. Set **1 OCPU / 6 GB** (easier than 2/12)
6. Add SSH key → Generate key pair → Download `.key` + `.pub`
7. Create

## 🔧 ARM Auto-Provision Script

When capacity is full, run a retry script. See `references/arm-provision-script.md` for the full script and `scripts/oracle-arm-cron.sh` for the cron wrapper.

### Usage

```bash
# One-shot check
python3 ~/.local/bin/oracle-arm-provision.py

# List regions with ARM shapes
python3 ~/.local/bin/oracle-arm-provision.py --list-regions

# Cron mode (quiet, exit 0 always to avoid error alerts)
python3 ~/.local/bin/oracle-arm-provision.py --cron

# Custom specs
python3 ~/.local/bin/oracle-arm-provision.py --ocpus 1 --memory 6

# Wait mode (retries every 60s)
python3 ~/.local/bin/oracle-arm-provision.py --wait
```

### Cron Setup

```bash
# Create wrapper script
cat > ~/.hermes/scripts/oracle-arm-cron.sh << 'EOF'
#!/bin/bash
exec python3 /data/data/com.termux/files/home/.local/bin/oracle-arm-provision.py --cron
EOF
chmod +x ~/.hermes/scripts/oracle-arm-cron.sh
```

Then create a cron job via the `cronjob` tool:
- `no_agent: true` (script mode, no LLM cost)
- `script: oracle-arm-cron.sh` (relative to `~/.hermes/scripts/`)
- `schedule: "*/15 * * * *"`

**PITFALL — Script path resolution with no_agent:** The `script` field when `no_agent: true` resolves relative to `~/.hermes/scripts/`. Use a wrapper `.sh` script if you need to pass arguments. Absolute paths with arguments like `python3 /path/to/script.py --flag` are treated as a single filename (fails).

**PITFALL — Exit code:** In cron mode, exit 0 always (out-of-capacity is normal, not an error). Exit 1 triggers an error alert to the user every 15 minutes.

**PITFALL — Cron Python PATH:** Cron runs with a minimal `$PATH` that does NOT include the Hermes virtual environment. Scripts that import `oci` (or other pip-installed modules) will fail with `ModuleNotFoundError` even when the module is installed in the Hermes venv.

Fix — always use the full venv Python path in cron:

```bash
# ❌ System Python (fails silently)
*/10 * * * * python3 ~/script.py >> ~/log 2>&1

# ✅ Hermes venv Python (works)
*/10 * * * * /home/opc/hermes-env/bin/python3 ~/script.py >> ~/log 2>&1
```

The Hermes venv is at `~/hermes-env/` on the VPS. Modules installed via `uv pip install` are only resolvable when using its Python interpreter.

## 🌐 Public IP Assignment

When creating a new Oracle instance, you must explicitly assign a public IP. This can be done via:

### Option A: Console (browser)

1. Instance details → Scroll to **Quick actions** → **Connect public subnet to internet** (auto-creates IGW + NSG + route table)
2. After that, instance → **Attached VNICs** → click VNIC name
3. **Resources** → **IP Addresses** → **Create Public IP**
4. Choose **Ephemeral** → **Create**

### Option B: OCI CLI

Requires OCI config for the target account.

**PITFALL — VNIC OCID vs Private IP OCID:** `oci network public-ip create` requires a **private IP OCID**, NOT a VNIC OCID. You must look up the private IP first.

```bash
# 1. Get VNIC list for instance
oci --profile PROFILE compute instance list-vnics \
  --instance-id $INSTANCE_OCID
# Note: 'list-vnic-attachments' subcommand does NOT exist in this CLI version

# 2. Get private IP OCID from the VNIC
oci --profile PROFILE network private-ip list \
  --vnic-id $VNIC_OCID --all \
  --query 'data[?is-primary==`true`].{"id":id, "ip":"ip-address"}'

# 3. Create ephemeral public IP for the private IP
oci --profile PROFILE network public-ip create \
  --compartment-id $TENANCY_OCID \
  --lifetime EPHEMERAL \
  --private-ip-id $PRIVATE_IP_OCID
```

### Note on secondary IPs

A VNIC can have multiple private IPs (primary + secondary). Each secondary IP can have its own ephemeral public IP. The console may show extra public IPs from a prior "Connect public subnet to internet" quick action — these will belong to secondary private IPs, not the primary one.

## 🔥 Firewall (NSG) Rules

New instances have **no ingress rules** by default — SSH will time out.

### Console

1. ☰ Menu → Networking → Network Security Groups
2. Click the NSG (e.g. `ig-quick-action-NSG`)
3. **Add Rules**:
   - Source: `0.0.0.0/0`
   - Protocol: TCP
   - Port: **22**
   - Description: `SSH`
4. Add

### OCI CLI

**PITFALL — `direction` field is REQUIRED.** Without it you get `InvalidParameter: securityRules[0].direction must not be null`.

```bash
oci --profile PROFILE network nsg rules add \
  --nsg-id $NSG_OCID \
  --security-rules '[{
    "source":"0.0.0.0/0",
    "protocol":"6",
    "description":"SSH",
    "tcpOptions":{"destinationPortRange":{"min":22,"max":22}},
    "isStateless":false,
    "direction":"INGRESS"
  }]'
```

**PITFALL — Security list creation requires `egressSecurityRules`.** When creating a security list via Python SDK or CLI, `egress_security_rules` is mandatory. Without it, Oracle returns `egressSecurityRules must not be null`.

## 🔧 Recovering a Stuck Instance

If an instance is stuck in `STOPPING` for 5+ minutes:

**Situation:** Usually caused by calling SOFTRESET while dnf/yum was mid-transaction (e.g., a timed-out SSH command running `sudo dnf update`).

**What works:**
- **Wait.** Oracle eventually completes the stop (can take 10-30 min).
- **No concurrent actions allowed.** Once stuck in STOPPING, all other actions (STOP, RESET, START) return HTTP 409 Conflict.
- **Do NOT terminate** unless you're willing to lose the instance.

**Prevention:** Avoid running `dnf update` through SSH from tool calls with aggressive timeouts. Use:
```bash
nohup sudo dnf update -y > /tmp/dnf.log 2>&1 &
```

## 🔐 SSH Setup

```bash
# Save private key
cat > ~/.ssh/oracle-osaka << 'KEY'
-----BEGIN RSA PRIVATE KEY-----
...
-----END RSA PRIVATE KEY-----
KEY
chmod 600 ~/.ssh/oracle-osaka

# Connect
ssh -i ~/.ssh/oracle-osaka opc@<PUBLIC_IP>
```

## 🔑 SSH Key Generation for New Instances

Generate a dedicated key pair for each instance (or account):

```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/<key-name> -N ''
```

This creates `~/.ssh/<key-name>` (private) and `~/.ssh/<key-name>.pub` (public).

Pass the **public key file** during instance launch:
```bash
oci compute instance launch \
  ... \
  --ssh-authorized-keys-file ~/.ssh/<key-name>.pub
```

**PITFALL — `--metadata '{"ssh_authorized_keys": "$PUB_KEY"}'` can give "Invalid format for ssh public key".** Shell variable interpolation inside single quotes does not expand `$PUB_KEY`. The literal string `$PUB_KEY` gets sent, which is not a valid SSH key format. Always use `--ssh-authorized-keys-file <file>` instead.

## 📁 OCI CLI Multi-Account Config

When managing multiple Oracle accounts, use separate profiles:

```ini
# ~/.oci/config

[DEFAULT]
user=ocid1.user.oc1..aaaa...singapore
fingerprint=xx:xx:xx:...
tenancy=ocid1.tenancy.oc1..aaaa...singapore
region=ap-singapore-1
key_file=~/.oci/singapore_key.pem

[OSAKA]
user=ocid1.user.oc1..aaaa...osaka
fingerprint=xx:xx:xx:...
tenancy=ocid1.tenancy.oc1..aaaa...osaka
region=ap-osaka-1
key_file=~/.oci/osaka_key.pem
```

Usage: `oci --profile OSAKA compute instance list ...`

## 🖼️ Community Images vs Platform Images for ARM

When using OCI CLI (`oci compute instance launch`), ARM (A1.Flex) instances **require platform images** that explicitly list support for the ARM shape. Community images — where `listing-type` is `null` — generally do NOT support `VM.Standard.A1.Flex`.

**How to check if any image supports A1.Flex in your region/account:**

```bash
oci compute image list --all --compartment-id $TENANCY_OCID --region $REGION \
  | jq '[.data[] | select(."shape-compatible-with" != null and 
         (."shape-compatible-with" | contains(["VM.Standard.A1.Flex"])))]'
```

If the result is `[]` (empty array), **no images support A1.Flex** in this region/account — ARM cannot be launched via CLI regardless of capacity.

**Error signature for image incompatibility:**
```
ServiceError: {"message": "Shape VM.Standard.A1.Flex is not valid for image ..."}
```

This is **different** from:
- `"Out of host capacity"` → ARM slot is full, retry later
- `"LimitExceeded"` → free tier quota used up
- `"Invalid ShapeConfig"` → missing `--shape-config` for flexible shapes

**Root causes when no images support A1.Flex:**
1. **Account not upgraded to PAYG** — some regions only publish ARM-compatible platform images to paid accounts
2. **Region has no ARM images published** — Oracle may not have made them available yet

**Workarounds:**
1. **Upgrade to PAYG** via Console → Billing → Upgrade (stays within free limits)
2. **Launch from Console** — the browser may have access to platform images the CLI doesn't list
3. **Use AMD `VM.Standard.E2.1.Micro`** instead — always available, no image compatibility issues

**PITFALL — `shape-config` is required for flexible shapes (A1.Flex).** When launching A1.Flex via CLI, you MUST include:
```bash
--shape-config '{"ocpus": 2, "memory_in_gbs": 12}'
```
Without it, you get: `"Invalid ShapeConfig: null (Cannot launch flexible instance without ShapeConfig)"`

The AMD micro (`VM.Standard.E2.1.Micro`) is NOT a flexible shape — no `--shape-config` needed.

## 🔥 Firewall (Security List) Rules — PITFALL: Update Replaces All Rules

When using `oci network security-list update` with `--ingress-security-rules`, the `--force` flag **replaces all existing ingress rules** with the ones you specify. It does NOT append.

```bash
# ❌ DANGER: This removes ALL existing ingress rules (only SSH survives)
oci network security-list update \
  --security-list-id $SL_ID \
  --ingress-security-rules '[{"source":"0.0.0.0/0","protocol":"6",
    "tcp-options":{"destination-port-range":{"min":22,"max":22}},
    "description":"SSH from anywhere"}]' \
  --force

# ✅ CORRECT: Include existing rules alongside new ones
oci network security-list update \
  --security-list-id $SL_ID \
  --ingress-security-rules '[
    {"source":"0.0.0.0/0","protocol":"6",
     "tcp-options":{"destination-port-range":{"min":22,"max":22}},
     "description":"SSH from anywhere"},
    {"source":"0.0.0.0/0","protocol":"1",
     "description":"ICMP (ping)"}
  ]' \
  --force
```

**Safer alternative:** Use NSG (Network Security Group) rules instead — those use `nsg rules add` which actually appends:
```bash
oci network nsg rules add --nsg-id $NSG_ID \
  --security-rules '[{"source":"0.0.0.0/0","protocol":"6",
    "tcpOptions":{"destinationPortRange":{"min":22,"max":22}},
    "isStateless":false,"direction":"INGRESS"}]'
```

## 💾 Swap is Mandatory on AMD Micro

VM.Standard.E2.1.Micro has very little usable RAM:
- **Oracle Linux 9:** ~498 MB usable
- **Oracle Linux 7:** ~668 MB usable (144 MB more — 30% advantage)

**Always create swap before any package management:**

```bash
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile \
  && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

Without swap, running dnf/yum on the micro shape will OOM-kill the SSH daemon, making the instance unreachable for 5-30 minutes.

## 🖥️ Oracle Linux 7 vs 9 on AMD Micro

| Aspect | OL7.9 | OL9 |
|--------|-------|-----|
| Usable RAM | **668 MB** ✅ | 498 MB |
| Package manager | yum (light) | dnf (heavy) |
| Git install | `yum install -y git --noplugins -C` ✅ | `dnf` OOMs ❌ |
| Hermes install | Possible with swap | Very hard |
| EOL | 2024 (security updates continue) | Supported |

**Recommendation:** Use OL7.9 images for the AMD micro shape. The extra 170 MB + lighter yum makes package management actually work.

**PITFALL — `yum` on OL7 with no cache:** First run downloads metadata. Use `-C` (use cache only) on subsequent runs, or run the first install with a long timeout (2-3 minutes). The `--noplugins` flag reduces memory overhead.

## 🔄 Hermes Agent on AMD Micro

The Hermes install script (`install.sh`) tries to:
1. Install Python 3.11 via uv ✅ (works, ~50 MB)
2. Install git ❌ (needs dnf/yum)
3. Install Node.js ~40 MB ❌ (causes OOM on micro)
4. pip install hermes-agent

**Strategy for low-RAM VPS:**

**Option A — Let cloud-init handle it:**
```yaml
#cloud-config
package_upgrade: false
runcmd:
  - fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  - yum install -y git --noplugins -C 2>&1 | tail -3
  - curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash 2>&1 | tail -5
  - echo DONE > /home/opc/hermes-done.txt
```
⚠️ **PITFALL — Do NOT list packages under `packages:` in cloud-init.** That triggers dnf before swap exists, causing OOM. Use `runcmd` with `yum --noplugins` instead.

**Option B — Manual (SSH step by step):**
```bash
# 1. Create swap first
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile \
  && sudo mkswap /swapfile && sudo swapon /swapfile

# 2. Install git (lighter yum with --noplugins)
sudo yum install -y git --noplugins -C

# 3. Run Hermes installer
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```
Wait 2-3 minutes between each step for the system to stabilize.

**Option C — pip install (skip Node.js):**
After Python is installed via uv (from the installer):
```bash
export PATH="$HOME/.hermes/bin:$HOME/.local/bin:$PATH"
uv pip install hermes-agent
```
This installs Hermes from PyPI without the Node.js dependency. The browser tool will not work (missing Node.js), but the CLI/agent core works fine.

**Option D — Miniconda (bypasses missing Python 3.11):**
When Oracle Linux ships Python 3.9 and dnf/yum OOM trying to install Python 3.12+ (common on 512MB AMD Micro), use Miniconda instead. Miniconda's base Python is typically 3.14+, and it runs entirely from user home — no root or dnf needed.

```bash
# 1. Download Miniconda (~189 MB)
cd /tmp
curl -sL -o miniconda.sh 'https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh'

# 2. Install (no sudo)
bash miniconda.sh -b -p /home/opc/miniconda3

# 3. Accept ToS (required by newer conda versions)
export PATH=/home/opc/miniconda3/bin:$PATH
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

# 4. Create environment with Python 3.12
conda create -n hermes python=3.12 -y

# 5. Install Hermes
conda run -n hermes pip install hermes-agent

# 6. Verify
conda run -n hermes hermes --version
# → Hermes Agent v0.19.0

# 7. Use Hermes
export PATH="/home/opc/miniconda3/envs/hermes/bin:$PATH"
```

**⚠️ PITFALL — conda ToS acceptance required.** Newer conda versions (>24.0) block package downloads until ToS is accepted. Run `conda tos accept` before `conda create`. Without this, the environment creation silently fails with `EnvironmentLocationNotFound`.

**⚠️ PITFALL — Miniconda download timeout.** On a 512MB VPS, curl downloading 189MB can take 30-60s. Use a generous timeout (120s+) or download separately. The download succeeds even on constrained VPS (tested on Mumbai AMD Micro).

**Performance note:** Base conda install + environment creation takes ~3-5 min total on 512MB RAM. Hermes v0.19.0 installed this way uses ~2GB disk but runs fine within the remaining RAM (+ swap).

## 🧰 Hermes Remote Management (Post-Install Operations)

After Hermes is installed on an Oracle VPS, common remote operations:

### Check If Hermes Is Running

```bash
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> '
  echo "=== Process ==="
  ps aux | grep "hermes serve" | grep -v grep
  echo "=== Port ==="
  ss -tlnp | grep 9119 || echo "no listener on 9119"
  echo "=== Version ==="
  /home/opc/hermes-env/bin/hermes --version 2>/dev/null || echo "not in PATH"
'
```

Expected output when running: a Hermes Python process + port 9119 in LISTEN state.
Expected output when not running: empty process list, "no listener on 9119".

### Start Hermes in Background

No screen/tmux needed — use nohup:

```bash
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> '
  nohup /home/opc/hermes-env/bin/hermes serve \
    > /home/opc/hermes.log 2>&1 &
  echo "PID=$!"
'
```

**⚠️ PITFALL — `hermes serve` blocks the SSH session.** The `nohup ... &` wrapper runs it in background and returns immediately. Without `&`, the SSH command hangs until timeout (and the process may not survive the broken SSH pipe).

Wait 2-3 seconds, then verify:

```bash
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> '
  sleep 2
  ps aux | grep "hermes serve" | grep -v grep
  curl -s http://127.0.0.1:9119/health 2>/dev/null || \
    curl -s http://127.0.0.1:9119/ 2>/dev/null || \
    echo "no response"
'
```

### Port Conflict (Port 9119 Already in Use)

When a duplicate start produces:
```
ERROR: [Errno 98] error while attempting to bind on address ('127.0.0.1', 9119): address already in use
```

**Diagnose:**
```bash
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> '
  lsof -i :9119
  # or
  ss -tlnp | grep 9119
'
```

**Fix — kill duplicate, keep original:**
```bash
# Kill a specific duplicate PID
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> 'kill <DUPLICATE_PID>'

# Or restart cleanly (kill all, then start):
ssh -i ~/.ssh/<key> opc@<PUBLIC_IP> '
  pkill -f "hermes serve" 2>/dev/null
  sleep 2
  nohup /home/opc/hermes-env/bin/hermes serve \
    > /home/opc/hermes.log 2>&1 &
  echo "Restarted PID=$!"
'
```

### Health Check

The headless backend (`hermes serve`) responds on port 9119:
```bash
curl -s http://127.0.0.1:9119/
# {"error":"Headless backend: web UI disabled — use `hermes dashboard` for browser UI."}
```
A response (even an error) = running. No response = not running or wrong port.

### Default Hermes Locations on Oracle VPS

| Item | Path |
|------|------|
| Binary | `/home/opc/hermes-env/bin/hermes` (or `~/miniconda3/envs/hermes/bin/hermes`) |
| Log | `/home/opc/hermes.log` (from nohup redirect) |
| Config | `/home/opc/.hermes/config.yaml` |
| Skills | `/home/opc/.hermes/skills/` |
| Cron | `/home/opc/.hermes/cron/` |

## 🐍 OCI Python SDK

Installed on Termux Android:

```bash
pip install oci
# or check: python3 -c "import oci; print('ok')"
```

**PITFALL — API differences between CLI and SDK:** The OCI Python SDK uses method names like `client.list_shapes()` while the CLI uses subcommands like `oci compute shape list`. When using the SDK directly, check `base_client.config`, not `api_client.config`.

**PITFALL — `assign_public_ip` must be in `create_vnic_details`:** When launching an instance via the Python SDK, do NOT pass `assign_public_ip` as a top-level parameter:

```python
# ❌ WRONG — "Unrecognized keyword arguments: assign_public_ip"
oci.core.models.LaunchInstanceDetails(
    ..., assign_public_ip=True)

# ✅ CORRECT — nest inside CreateVnicDetails
oci.core.models.LaunchInstanceDetails(
    ...,
    create_vnic_details=oci.core.models.CreateVnicDetails(
        assign_public_ip=True
    ),
    display_name='my-instance'
)
```

This is different from the CLI where `--assign-public-ip true` is a top-level flag.

## 🧪 Verify Instance

```bash
ssh -i ~/.ssh/oracle-osaka opc@<IP> "hostname; free -h; uname -m; df -h /"
```

Expected output for AMD micro:
```
vvt
               total        used        free      shared  buff/cache   available
Mem:           946Mi       463Mi        66Mi       3.0Mi       558Mi       482Mi
x86_64
/dev/mapper/ocivolume-root   30G  5.7G   24G  20% /
```

## 🆙 Home Region Stuck in Osaka/Singapore? Use PAYG Upgrade

If your home region is Osaka (or Singapore/Seoul/Mumbai) and the ARM retry script has been running for days with no success:

**The ARM capacity priority is lowest for Free Tier accounts.** Upgrade to PAYG (Pay As You Go) to get higher provisioning priority. You stay within always-free limits — no charges unless you exceed them.

### Find Your Cloud Account Name

The Oracle login page asks for a **"Cloud Account Name"** (also called tenant name) — **this is NOT your email address.** The cloud account name is a short identifier like `truong93003` that was chosen at signup.

**How to find it (via OCI CLI on an existing VPS):**

```bash
python3 -c "
import oci
config = oci.config.from_file()
identity = oci.identity.IdentityClient(config)
print(identity.get_tenancy(config['tenancy']).data.name)
"
```

**How to find it (if no VPS exists):**

Check your OCI config file at `~/.oci/config` — the tenancy OCID is there. Or check any saved configuration/notes from account creation. If you only have the email, ask the user to search their email for "Oracle Cloud" signup confirmation — the tenant name is usually in the welcome email.

### Login URL (bypasses Oracle marketing page)

Use this direct URL instead of going through `oracle.com/cloud/sign-in.html`:

```text
https://cloud.oracle.com/?tenant=<cloud_account_name>
```

This redirects to the correct IDCS identity domain login page where you enter your email + password.

**PITFALL — `cloud.oracle.com/?tenant=email%40gmail.com` returns "Invalid tenant name"** because the tenant is NOT the email. Always use the cloud account name (e.g., `truong93003`), not the email address.

**IDCS login flow:**
1. `https://cloud.oracle.com/?tenant=<name>` redirects to Osaka SOUP endpoint
2. Then to `https://idcs-<uuid>.identity.oraclecloud.com/ui/v1/signin`
3. The sign-in page shows "Cloud Account Name: <tenant>" and a username/password form
4. The login form is rendered by Oracle JET (RequireJS modules) — input fields are in shadow DOM
5. After login, you land on the OCI console

### Upgrade Steps

1. ☰ Menu → **Billing & Cost Management** → **Upgrade**
2. Select **Pay As You Go**
3. Enter credit card info (Visa/MasterCard)
4. Confirm

**There is no API for this — console only.** Selenium/Playwright automation will not work — the Oracle IDCS login page uses Oracle JET web components (shadow DOM) with RequireJS dynamic loading AND is protected by Akamai edge policies that block automated browsers (403 on `/v2/cloudAccount`). Do not attempt to automate the upgrade flow. Guide the user through manual console steps.

### After Upgrade

1. The ARM retry script now has higher priority
2. You can also subscribe to additional regions (but ARM free tier still only in home region)
3. For fresh ARM attempts, consider creating a NEW account in an easy region (Dubai, US East)
4. Share OCI tenancy name across sessions — save to memory

**⚠️ Verified: PAYG does NOT guarantee ARM capacity.** Even after upgrading to PAYG, launching an ARM A1 instance in a crowded region (Singapore) still returns `"Out of host capacity" (InternalError 500)`. PAYG gives higher provisioning *priority* within the free tier, but if there is literally no physical ARM capacity in the region, PAYG cannot create instances.

**⚠️ Verified: PAYG free tier still limited to 1 region.** Attempting to subscribe to an additional region (US East Ashburn) after PAYG upgrade returns `"TenantCapacityExceeded"` — free tier accounts cannot subscribe to more than 1 region, PAYG or not.

## 💡 Free Tier vs Paid

| Feature | Free | Paid (PAYG) |
|---------|:----:|:-----------:|
| ARM instance | 2 OCPU / 12 GB max | Unlimited |
| Regions | Home region only | All subscribed regions |
| Support | Community only | Oracle support |
| ARM provisioning priority | **Lowest** | **Higher** (meaningful for crowded regions) |
| Upgrade path | Upgrade anytime | N/A |

## 📚 References

| File | Content |
|------|---------|
| `references/arm-provision-script.md` | Full Python auto-provision script with OCI SDK, retry logic, VCN creation |
| `references/payg-upgrade.md` | Detailed PAYG upgrade session info — IDCS endpoints, login URLs, Tenancy OCIDs |
| `references/arm-image-compatibility.md` | ARM launch failure pattern — non-PAYG accounts, community vs platform images, fallback to AMD |
| `scripts/oracle-arm-cron.sh` | Cron wrapper for silent retry |
