# Oracle ARM Auto-Provision Script

Full script at `~/.local/bin/oracle-arm-provision.py`

## Quick Start

```bash
# Check ARM capacity in home region
python3 oracle-arm-provision.py --list-regions

# Single provisioning attempt
python3 oracle-arm-provision.py

# Retry every 60s until success
python3 oracle-arm-provision.py --wait

# Cron mode (1 pass, silent exit)
python3 oracle-arm-provision.py --cron

# Try with reduced resources (easier to get slot)
python3 oracle-arm-provision.py --ocpus 1 --memory 6
```

## How It Works

1. Authenticates via OCI SDK (uses `~/.oci/config`)
2. Lists availability domains in home region
3. Checks if VM.Standard.A1.Flex shape is available
4. If yes, creates VCN/subnet (if needed), then launches instance
5. Assigns ephemeral public IP automatically
6. Saves instance info to `~/.oracle-arm-info.json`

## Key Details

- **Home region only** — free tier cannot use other regions
- **Exit code 0 on failure** — so cron doesn't spam error alerts
- **Log**: `~/.oracle-arm-provision.log`
- **Instance info**: `~/.oracle-arm-info.json`

## Limitations

- Requires OCI Python SDK (`pip install oci`) and configured `~/.oci/config`
- Only checks the configured home region (free tier restriction)
- Does not handle the final `Out of host capacity` — that's the Oracle service, not the script
