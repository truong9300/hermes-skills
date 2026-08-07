# Oracle ARM Auto-Provision Script

Full working Python script using OCI SDK. Created for Oracle free tier ARM (A1.Flex) provisioning.
Save as `~/.local/bin/oracle-arm-provision.py` and make executable.

```python
#!/usr/bin/env python3
"""
Oracle ARM Free Tier Auto-Provision

Usage:
  python3 oracle-arm-provision.py                    # Single run
  python3 oracle-arm-provision.py --cron             # Cron mode (exit 0 always)
  python3 oracle-arm-provision.py --wait             # Retry every 60s until success
  python3 oracle-arm-provision.py --ocpus 1 --memory 6  # Custom specs (easier to get)
"""

import argparse, json, os, sys, time
from datetime import datetime

try:
    import oci
except ImportError:
    print("Need: pip install oci")
    sys.exit(1)

LOG_FILE = os.path.expanduser("~/.oracle-arm-provision.log")
INFO_FILE = os.path.expanduser("~/.oracle-arm-info.json")
SSH_PUB_KEY = os.path.expanduser("~/.ssh/id_rsa.pub")
VM_NAME = "hermes-arm"
VM_SHAPE = "VM.Standard.A1.Flex"
VM_OCPUS = 2
VM_MEMORY_GB = 12
VM_BOOT_VOLUME_GB = 100


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    with open(LOG_FILE, "a") as f: f.write(line + "\n")
    print(line)


def get_client():
    try:
        config = oci.config.from_file()
        return oci.core.ComputeClient(config), config
    except Exception as e:
        log(f"Config error: {e}")
        return None, None


def list_availability_domains(identity_client, compartment_id):
    return identity_client.list_availability_domains(compartment_id).data


def find_compatible_image(client, compartment_id):
    images = client.list_images(
        compartment_id, operating_system="Oracle Linux",
        shape=VM_SHAPE, sort_by="TIMECREATED", sort_order="DESC",
    ).data
    return images[0] if images else None


def check_capacity(compute_client, compartment_id):
    identity_client = oci.identity.IdentityClient(
        compute_client.base_client.config  # NOT api_client.config!
    )
    ads = list_availability_domains(identity_client, compartment_id)
    results = []
    for ad in ads:
        try:
            shapes = compute_client.list_shapes(
                compartment_id, availability_domain=ad.name
            ).data
            a1 = [s for s in shapes if "A1.Flex" in s.shape]
            if a1:
                image = find_compatible_image(compute_client, compartment_id)
                if image: results.append((ad.name, image))
                log(f"  {'OK' if a1 else '--'} {ad.name}: {'ARM' if a1 else 'no A1'}")
            else:
                log(f"  -- {ad.name}: no A1.Flex")
        except oci.exceptions.ServiceError as e:
            log(f"  -- {ad.name}: {e.message}" if hasattr(e, 'message') else str(e))
    return results


def get_or_create_vcn(virtual_network_client, compartment_id):
    vcns = virtual_network_client.list_vcns(compartment_id).data
    for vcn in vcns:
        if "hermes" in vcn.display_name.lower() or "free" in vcn.display_name.lower():
            subnets = virtual_network_client.list_subnets(
                compartment_id, vcn_id=vcn.id).data
            if subnets: return subnets[0]

    log("  Creating VCN...")
    vcn = virtual_network_client.create_vcn(oci.core.models.CreateVcnDetails(
        compartment_id=compartment_id, cidr_block="10.0.0.0/16",
        display_name="hermes-free-vcn", dns_label="hermes")).data
    oci.wait_until(virtual_network_client, virtual_network_client.get_vcn(vcn.id),
                   "lifecycle_state", "AVAILABLE")

    ig = virtual_network_client.create_internet_gateway(
        oci.core.models.CreateInternetGatewayDetails(
            compartment_id=compartment_id, vcn_id=vcn.id,
            is_enabled=True, display_name="hermes-igw")).data

    rt = virtual_network_client.create_route_table(
        oci.core.models.CreateRouteTableDetails(
            compartment_id=compartment_id, vcn_id=vcn.id,
            display_name="hermes-rt",
            route_rules=[oci.core.models.RouteRule(
                destination="0.0.0.0/0", network_entity_id=ig.id)])).data

    sl = virtual_network_client.create_security_list(
        oci.core.models.CreateSecurityListDetails(
            compartment_id=compartment_id, vcn_id=vcn.id,
            display_name="hermes-sl",
            egress_security_rules=[oci.core.models.EgressSecurityRule(
                destination="0.0.0.0/0", protocol="all",
                description="All outbound")],
            ingress_security_rules=[oci.core.models.IngressSecurityRule(
                source="0.0.0.0/0", protocol="6",
                tcp_options=oci.core.models.TcpOptions(
                    destination_port_range=oci.core.models.PortRange(min=22, max=22)),
                description="SSH")])).data

    subnet = virtual_network_client.create_subnet(
        oci.core.models.CreateSubnetDetails(
            compartment_id=compartment_id, vcn_id=vcn.id,
            cidr_block="10.0.0.0/24", display_name="hermes-pub-subnet",
            dns_label="pub", prohibit_public_ip_on_vnic=False,
            route_table_id=rt.id, security_list_ids=[sl.id])).data
    oci.wait_until(virtual_network_client,
                   virtual_network_client.get_subnet(subnet.id),
                   "lifecycle_state", "AVAILABLE")
    log("  VCN + subnet ready")
    return subnet


def try_provision():
    log("="*55)
    log(f"  ARM: {VM_SHAPE} {VM_OCPUS}O/{VM_MEMORY_GB}G")
    log("="*55)
    compute_client, config = get_client()
    if not compute_client: return False
    compartment_id = config.get("tenancy", "")

    available = check_capacity(compute_client, compartment_id)
    if not available:
        log("  No ARM capacity.")
        return False

    ad_name, image = available[0]
    log(f"  Using {ad_name}: {image.display_name}")

    network_client = oci.core.VirtualNetworkClient(config)
    subnet = get_or_create_vcn(network_client, compartment_id)
    if not subnet: return False

    ssh_key = ""
    if os.path.exists(SSH_PUB_KEY):
        with open(SSH_PUB_KEY) as f: ssh_key = f.read().strip()
    else:
        os.makedirs(os.path.dirname(SSH_PUB_KEY), exist_ok=True)
        os.system(f"ssh-keygen -t rsa -b 4096 -f {SSH_PUB_KEY.replace('.pub','')} -N '' -q")
        with open(SSH_PUB_KEY) as f: ssh_key = f.read().strip()

    try:
        instance = compute_client.launch_instance(
            oci.core.models.LaunchInstanceDetails(
                compartment_id=compartment_id,
                availability_domain=ad_name,
                display_name=VM_NAME, shape=VM_SHAPE,
                shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(
                    ocpus=VM_OCPUS, memory_in_gbs=VM_MEMORY_GB),
                source_details=oci.core.models.InstanceSourceViaImageDetails(
                    image_id=image.id,
                    boot_volume_size_in_gbs=VM_BOOT_VOLUME_GB),
                create_vnic_details=oci.core.models.CreateVnicDetails(
                    assign_public_ip=True, subnet_id=subnet.id),
                metadata={"ssh_authorized_keys": ssh_key})).data
        oci.wait_until(compute_client,
                       compute_client.get_instance(instance.id),
                       "lifecycle_state", "RUNNING", max_wait_seconds=180)
        vnics = compute_client.list_vnic_attachments(
            compartment_id, instance_id=instance.id).data
        public_ip = ""
        if vnics:
            vnic = network_client.get_vnic(vnics[0].vnic_id).data
            public_ip = vnic.public_ip or ""
        with open(INFO_FILE, "w") as f:
            json.dump({
                "instance_id": instance.id, "public_ip": public_ip,
                "shape": VM_SHAPE, "ocpus": VM_OCPUS,
                "memory_gb": VM_MEMORY_GB}, f, indent=2)
        log(f"  ARM CREATED! IP: {public_ip or '(assigned)'}")
        log(f"  ssh -i ~/.ssh/id_rsa opc@{public_ip}")
        return True
    except oci.exceptions.ServiceError as e:
        msg = str(e.message) if hasattr(e, 'message') and e.message else str(e)
        if "capacity" in msg.lower():
            log("  Out of capacity.")
        else:
            log(f"  Error: {msg}")
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cron", action="store_true")
    parser.add_argument("--wait", action="store_true")
    parser.add_argument("--ocpus", type=int, default=2)
    parser.add_argument("--memory", type=int, default=12)
    args = parser.parse_args()
    global VM_OCPUS, VM_MEMORY_GB
    VM_OCPUS, VM_MEMORY_GB = args.ocpus, args.memory

    if args.cron:   try_provision(); sys.exit(0)
    if args.wait:
        a = 0
        while True:
            a += 1; log(f"Attempt #{a}")
            if try_provision(): break
            time.sleep(60)
        return
    try_provision()

if __name__ == "__main__":
    main()
```

## OCI SDK Quirks

| Issue | Fix |
|-------|-----|
| `ComputeClient` has no `.list_availability_domains()` | Use `oci.identity.IdentityClient(config)` |
| `ComputeClient` has no `.api_client` | Use `.base_client.config` |
| Security list needs `egress_security_rules` | Egress must not be null |
| VNIC OCID ≠ private IP OCID | List private IPs: `network_client.list_private_ips(vnic_id=...)` |
| `ServiceError` may not have `.message` | Use `getattr(e, 'message', str(e))` |

## Cron Setup

Cron wrapper at `~/.hermes/scripts/oracle-arm-cron.sh`:
```bash
#!/bin/bash
exec python3 /path/to/oracle-arm-provision.py --cron
```

Cron job config:
- `no_agent: true` (script-only, no LLM)
- `script` is path **relative to `~/.hermes/scripts/`** (e.g. `oracle-arm-cron.sh`)
- Absolute paths with arguments (`python3 /path/script.py --flag`) are treated as a filename — use a wrapper script instead
- Exit 0 always to avoid spam alerts; out-of-capacity is normal
