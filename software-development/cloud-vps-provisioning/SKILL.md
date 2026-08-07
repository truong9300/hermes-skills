---
name: cloud-vps-provisioning
description: "Provision cloud VPS instances (Oracle/Google/AWS/Hetzner), install Hermes Agent on constrained environments, configure networking (public IP, NSG security rules, SSH), and manage free-tier ARM instances."
version: 1.0.0
author: Hermes Agent (auto-generated)
tags: [vps, oracle-cloud, provisioning, hermes-install, free-tier, linux]
---

# Cloud VPS Provisioning

Provision cloud VPS instances, install Hermes Agent on resource-constrained Linux, and manage networking. Covers Oracle Cloud free-tier specifically but generalises to Hetzner/Google/AWS.

## Scope

- Oracle Cloud free-tier: AMD micro (E2.1.Micro) and ARM (A1.Flex) instances
- Hermes Agent installation on low-memory Linux (498–668 MB RAM)
- Static binary installation for git when package managers are too heavy
- Network Security Group (NSG) rules for SSH/HTTP/HTTPS
- ARM instance auto-retry via cron

## Oracle Cloud Free Tier

### Home region is permanent
Picked at signup and **never changeable**. Free-tier accounts can only create Always-Free resources in their home region. Subscribing to other regions requires a paid account.

### Instance types

| Shape | CPU | RAM | Disk | Availability |
|-------|-----|-----|------|-------------|
| **VM.Standard.E2.1.Micro** | 1 OCPU AMD | 1 GB | 30 GB | Always available |
| **VM.Standard.A1.Flex** | up to 2 OCPU ARM | up to 12 GB | up to 200 GB | **Contested** — varies by region/time |

### Region ARM availability (from community reports)
- **Easiest**: São Paulo, Milan, Chuncheon, Hyderabad
- **Moderate**: Osaka, Mumbai, Seoul
- **Hardest**: Singapore, US East, London, Frankfurt, Tokyo

### Anatomy of an OCI VM

When provisioning via CLI or SDK:

- `Compartment ID` → tenancy OCID (root compartment)
- `Availability Domain` → AD name from `list_availability_domains()`
- `Image` → OS image OCID (OL7, OL8, OL9, Ubuntu)
- `Subnet` → public subnet OCID (must have internet gateway + route)
- `NSG` → network security group for firewall rules
- `SSH key` → public key injected at launch

Pitfall: The VNIC and private IP are SEPARATE resources. A public IP is created against a **private IP OCID**, not the VNIC OCID. To list private IPs:
```
oci network private-ip list --vnic-id <vnic-ocid> --all
```

### Assigning a public IP

```bash
# 1. Identify the private IP OCID
PRIV_IP_ID=$(oci --profile PROFILE network private-ip list \
  --vnic-id <vnic-ocid> --all \
  --query 'data[?contains("ip-address",`10.0.0.31`)].id | [0]')

# 2. Create ephemeral public IP
oci --profile PROFILE network public-ip create \
  --compartment-id <tenancy-ocid> \
  --lifetime EPHEMERAL \
  --private-ip-id "$PRIV_IP_ID"
```

### Adding SSH ingress rule

```bash
oci --profile PROFILE network nsg rules add \
  --nsg-id <nsg-ocid> \
  --security-rules '[{
    "source":"0.0.0.0/0","protocol":"6","description":"SSH",
    "tcpOptions":{"destinationPortRange":{"min":22,"max":22}},
    "isStateless":false,"direction":"INGRESS"
  }]'
```

## Hermes Installation on Low-Memory VPS

### The problem
Oracle Linux 9's `dnf` consumes too much memory (~300+ MB) for repo metadata processing on a 1 GB RAM instance, causing SSH timeouts and system unresponsiveness.

### Working approach: OL7 + swap + static git RPM + uv

**Step 1 — Create an Oracle Linux 7.9 instance** (uses `yum`, lighter than `dnf`)

**Step 2 — Add swap** (critical for memory-constrained instances):
```bash
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

**Step 3 — Install git via direct RPM download** (avoids yum repo metadata):
```bash
curl -sLo /tmp/git.rpm 'https://yum.oracle.com/repo/OracleLinux/OL7/latest/x86_64/getPackage/git-1.8.3.1-25.el7_9.x86_64.rpm'
sudo rpm -ivh /tmp/git.rpm
```

**Step 4 — Install uv + Python 3.11 + Hermes**:
```bash
curl -fsSL https://astral.sh/uv/install.sh | bash
source $HOME/.local/bin/env
uv python install 3.11
uv venv --python 3.11 ~/hermes-env
source ~/hermes-env/bin/activate
uv pip install hermes-agent
echo 'source ~/hermes-env/bin/activate' >> ~/.bashrc
```

**Step 5 — Fix greenlet compilation (if playwright needed)**:
```bash
uv pip install greenlet --only-binary :all:
```

### Pitfalls

- **Don't use cloud-init runcmd with dnf/yum** on micro instances — the package manager will consume all RAM and the system becomes unreachable via SSH for 5+ minutes.
- **OL9 dnf is too heavy** for 498 MB RAM even with swap. Use OL7 + yum or a static git binary.
- **Playwright's bundled node binary requires GLIBC >= 2.27** — OL7 (GLIBC 2.17) cannot run it. Use Selenium + xvfb instead if browser automation is needed.
- **OCI CLI JMESPath queries are brittle** — `data[?state==`RUNNING`]` often returns empty even when instances are running. Use `data[*].{name:"display-name",state:"lifecycle-state"}` without filters instead.
- **OCI CLI commands differ by version** — `list-vnic-attachments` may not exist; use `list-vnics` instead.

## Termux Android Browser Automation

Tested working on Termux (aarch64, Android 16):

```bash
pkg install chromium xorg-server-xvfb
# Binary: chromium-browser (not chromium)
# ChromeDriver: chromedriver
# Xvfb: xvfb-run
```

Selenium test:
```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.binary_location = '/data/data/com.termux/files/usr/lib/chromium/chrome'

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(
        '/data/data/com.termux/files/usr/bin/chromedriver'),
    options=options
)
driver.get('https://example.com')
driver.quit()
```

Run with `xvfb-run python3 script.py`.

**Note:** Facebook blocks headless/direct API login from non-browser clients (curl, requests). Use Selenium with mbasic.facebook.com or a Page Access Token via Graph API.

## LowendViet (Vietnamese VPS Provider)

**Control panel:** https://my.lowendviet.com  
**SSH port:** 22601 (non-standard)  
**Default user:** root  
**Typical spec:** 1 CPU / 2GB RAM / 20GB SSD / 1TB transfer / ~$6-7/mo

Key gotchas:
- **Password expires on first login** — use `expect` script or reset via control panel
- **apt needs `Acquire::ForceIPv4`** — IPv6 is unreachable and apt hangs with "Network is unreachable"
- Ubuntu 22.04 LTS default image

Full provider notes: `references/lowendviet-vps.md`

## SSH Connectivity Troubleshooting

If SSH "Connection timed out during banner exchange" on Oracle Cloud:

1. Check instance lifecycle state: `oci compute instance get --instance-id ... --query 'data."lifecycle-state"'`
2. If `STOPPING` — wait up to 10 min or terminate and recreate
3. If `RUNNING` — check NSG has SSH ingress rule (port 22, 0.0.0.0/0)
- If NSG is correct — instance OS may be stuck (ol9 dnf). Force-reboot via OCI: `oci compute instance action --action RESET`\n- **SOFTSTOP on free tier often hangs indefinitely.** STUCK at STOPPING for 5+ min → it won't recover. Use `oci compute instance terminate --force` and launch fresh. Avoid SOFTSTOP on E2.1.Micro instances.
5. If still failing — terminate and launch fresh instance
