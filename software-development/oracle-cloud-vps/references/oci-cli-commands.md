# OCI CLI Common Commands (Session Reference)

## Finding Running Instances

```bash
# JMESPath may return empty — use Python parsing instead
oci --profile PROFILE compute instance list \
  --compartment-id $TENANCY_OCID --all 2>&1 | \
  python3 -c "import json,sys; d=json.load(sys.stdin); [print(i['id']) for i in d.get('data',[]) if i.get('lifecycle-state')=='RUNNING']"
```

## Getting VNIC Info + Public IP

```bash
# List VNICs for an instance
oci --profile PROFILE compute instance list-vnics --instance-id <INST_OCID> --all

# Get just the public IP
oci --profile PROFILE compute instance list-vnics --instance-id <INST_OCID> --all \
  --query 'data[0].{"public-ip":"public-ip"}'
```

Note: some CLI versions use `list-vnic-attachments` instead of `list-vnics`. Check with `--help`.

## Creating a Public IP

```bash
# 1. Find private IP OCID
oci --profile PROFILE network private-ip list --vnic-id <VNIC_OCID> --all

# 2. Create ephemeral public IP
oci --profile PROFILE network public-ip create \
  --compartment-id $TENANCY_OCID \
  --lifetime EPHEMERAL \
  --private-ip-id <PRIVATE_IP_OCID>
```

## Adding SSH to NSG

```bash
oci --profile PROFILE network nsg rules add \
  --nsg-id <NSG_OCID> \
  --security-rules '[
    {
      "source":"0.0.0.0/0",
      "protocol":"6",
      "description":"SSH",
      "tcpOptions":{"destinationPortRange":{"min":22,"max":22}},
      "isStateless":false,
      "direction":"INGRESS"
    }
  ]'
```

## Power Management

| Command | Effect | When to use |
|---------|--------|-------------|
| `SOFTRESET` | Graceful reboot | Normal case |
| `RESET` | Hard power cycle | When SOFTRESET stuck >5 min |
| `STOP` | Power off | Before reconfig |
| `terminate --force` | Delete instance | When stuck in STOPPING/TERMINATING |

## Stuck Instance Recovery

If an instance gets stuck in STOPPING state (e.g., SOFTRESET while dnf running):
1. Wait 5 minutes — Oracle may complete the shutdown
2. Try `action RESET` — hard power cycle
3. If still stuck, force terminate: `terminate --instance-id ... --force`
4. Create a fresh instance
