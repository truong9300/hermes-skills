# ARM Image Compatibility: Non-PAYG Account Failure Pattern

## Scenario

Mumbai region (AP-MUMBAI-1), non-PAYG free tier account. User requested ARM (VM.Standard.A1.Flex) with 2 OCPU.

## Attempt Sequence

1. **Ubuntu 20.04 image** via `oci compute instance launch`:
   ```
   Error: Shape VM.Standard.A1.Flex is not valid for image ocid1.image...
   ```

2. **Oracle Linux 9.8 image** (latest platform image):
   ```
   Error: Shape VM.Standard.A1.Flex is not valid for image ocid1.image...
   ```

3. **All images have `listing-type: null`** — no platform images visible via CLI.

4. **Query for A1.Flex-compatible images returns empty:**
   ```bash
   oci compute image list --all --compartment-id $TENANCY --region $REGION \
     | jq '[.data[] | select(."shape-compatible-with" != null and 
            (."shape-compatible-with" | contains(["VM.Standard.A1.Flex"])))]'
   # → []
   ```

## Root Cause

Non-PAYG free tier account in Mumbai — Oracle **does not publish ARM-compatible platform images** to this account/region combination. The account only sees community images (`listing-type: null`), none of which support A1.Flex.

This is **not** an "out of host capacity" issue — the images themselves don't exist in the catalog.

## Resolution

Fell back to **VM.Standard.E2.1.Micro** (AMD), which launched successfully:

```bash
oci compute instance launch \
  --compartment-id $TENANCY \
  --availability-domain "nOpH:AP-MUMBAI-1-AD-1" \
  --image-id ocid1.image.oc1.ap-mumbai-1.aaaaaaaaahwwkdwwfb5gkrbooxatfsbxtbnfj5db6ps3bbikcjjbhagukanq \
  --shape VM.Standard.E2.1.Micro \
  --subnet-id $SUBNET_ID \
  --assign-public-ip true \
  --ssh-authorized-keys-file ~/.ssh/mumbai_ssh_key.pub \
  --display-name Mumbai
```

## Osaka Confirmation (2026-07-22)

The Osaka account (truong93003, home region AP-OSAKA-1) also has **no ARM capacity**:

1. **Oracle Linux 9.8 image** via CLI — `TooManyRequests` (rate limit), then `RequestException: connection timed out` from Termux.

2. **Python SDK launch from within the region** (via hermes-vps at 217.142.255.84):
   ```python
   compute.launch_instance(LaunchInstanceDetails(
       availability_domain='pHyi:AP-OSAKA-1-AD-1',
       shape='VM.Standard.A1.Flex',
       shape_config=LaunchInstanceShapeConfigDetails(ocpus=2.0, memory_in_gbs=12.0),
       create_vnic_details=CreateVnicDetails(assign_public_ip=True),
       ...
   ))
   ```
   Result: `{"code": "InternalError", "message": "Out of host capacity."}`

3. **No A1.Flex-compatible images** returned from `shape-compatible-with` query.

### Python SDK Deployment Pattern (when OCI CLI is unavailable on the target VPS)

When the OCI CLI binary isn't installed but the Python SDK is available:

1. Write the launch script locally with the raw Python SDK calls
2. `scp -i <key> script.py user@vps:/tmp/`
3. Run on the VPS: `python3 /tmp/script.py`

**Key SDK quirk:** `assign_public_ip` is NOT a top-level `LaunchInstanceDetails` parameter. Must be nested:
```python
create_vnic_details=oci.core.models.CreateVnicDetails(
    assign_public_ip=True
)
```
Using it as a top-level keyword raises: `"Unrecognized keyword arguments: assign_public_ip"`

## Lessons

1. **`--shape-config` is mandatory for A1.Flex** — `"Invalid ShapeConfig: null (Cannot launch flexible instance without ShapeConfig)"`
2. **Security list update replaces ALL rules** — `oci network security-list update ... --force` overwrites ingress rules entirely
3. **SSH rule must be added before first connection attempt** — default security list has no ingress rules
4. **Use NSG rules for additive changes** — `oci network nsg rules add` appends rather than replaces
