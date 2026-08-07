#!/usr/bin/env python3
"""
Oracle ARM Free Tier Auto-Provision
====================================
Kiểm tra capacity và tự động tạo VM ARM (A1.Flex) free tier.
Chạy mỗi 10 phút qua cron cho đến khi tạo được.

Usage:
  python3 oracle-arm-provision.py                    # Kiểm tra + tạo (nếu có slot)
  python3 oracle-arm-provision.py --cron             # Cron mode (retry mỗi lần chạy)
  python3 oracle-arm-provision.py --wait             # Retry mỗi 60s cho đến khi được
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime

try:
    import oci
except ImportError:
    print("❌ Thiếu oci SDK. Cài: pip install oci")
    sys.exit(1)

# === CONFIG ===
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
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")
    print(line)


def get_client():
    """Get OCI compute client from default config."""
    try:
        config = oci.config.from_file()
        return oci.core.ComputeClient(config), config
    except Exception as e:
        log(f"❌ Lỗi config OCI: {e}")
        log("   Kiểm tra ~/.oci/config")
        return None, None


def list_availability_domains(identity_client, compartment_id):
    """List ADs."""
    return identity_client.list_availability_domains(compartment_id).data


def find_compatible_image(client, compartment_id):
    """Find latest Oracle Linux ARM image."""
    images = client.list_images(
        compartment_id,
        operating_system="Oracle Linux",
        shape=VM_SHAPE,
        sort_by="TIMECREATED",
        sort_order="DESC",
    ).data
    if not images:
        return None
    return images[0]


def check_capacity(compute_client, compartment_id):
    """Check ARM shape availability per AD."""
    identity_client = oci.identity.IdentityClient(compute_client.base_client.config)
    ads = list_availability_domains(identity_client, compartment_id)
    results = []

    for ad in ads:
        ad_name = ad.name
        try:
            shapes = compute_client.list_shapes(
                compartment_id,
                availability_domain=ad_name,
            ).data
            a1_shapes = [s for s in shapes if "A1.Flex" in s.shape]
            if a1_shapes:
                image = find_compatible_image(compute_client, compartment_id)
                if image:
                    results.append((ad_name, image))
                    log(f"  ✅ {ad_name}: ARM shape supported!")
                else:
                    log(f"  ⚠️  {ad_name}: Shape OK nhưng không có image")
            else:
                log(f"  ❌ {ad_name}: No A1.Flex shape")
        except oci.exceptions.ServiceError as e:
            if "Out of capacity" in str(e) or "LimitExceeded" in str(e):
                log(f"  ❌ {ad_name}: Out of capacity")
            else:
                log(f"  ❌ {ad_name}: {e.message}")
    return results


def get_or_create_vcn(compute_client, virtual_network_client, compartment_id):
    """Get or create VCN + subnet."""
    # Look for existing VCN
    vcns = virtual_network_client.list_vcns(compartment_id).data
    for vcn in vcns:
        if "hermes" in vcn.display_name.lower() or "free" in vcn.display_name.lower():
            subnets = virtual_network_client.list_subnets(compartment_id, vcn_id=vcn.id).data
            if subnets:
                log(f"  Reusing existing VCN: {vcn.display_name}")
                return subnets[0]

    log("  Tạo VCN mới...")
    vcn = virtual_network_client.create_vcn(oci.core.models.CreateVcnDetails(
        compartment_id=compartment_id,
        cidr_block="10.0.0.0/16",
        display_name="hermes-free-vcn",
        dns_label="hermes",
    )).data
    vcn_id = vcn.id
    oci.wait_until(virtual_network_client, virtual_network_client.get_vcn(vcn_id), "lifecycle_state", "AVAILABLE")

    ig = virtual_network_client.create_internet_gateway(oci.core.models.CreateInternetGatewayDetails(
        compartment_id=compartment_id, vcn_id=vcn_id, is_enabled=True, display_name="hermes-igw",
    )).data

    rt = virtual_network_client.create_route_table(oci.core.models.CreateRouteTableDetails(
        compartment_id=compartment_id, vcn_id=vcn_id, display_name="hermes-rt",
        route_rules=[oci.core.models.RouteRule(destination="0.0.0.0/0", network_entity_id=ig.id)],
    )).data

    sl = virtual_network_client.create_security_list(oci.core.models.CreateSecurityListDetails(
        compartment_id=compartment_id, vcn_id=vcn_id, display_name="hermes-sl",
        egress_security_rules=[
            oci.core.models.EgressSecurityRule(destination="0.0.0.0/0", protocol="all", description="Allow all outbound"),
        ],
        ingress_security_rules=[
            oci.core.models.IngressSecurityRule(source="0.0.0.0/0", protocol="6",
                tcp_options=oci.core.models.TcpOptions(destination_port_range=oci.core.models.PortRange(min=22, max=22)),
                description="SSH"),
            oci.core.models.IngressSecurityRule(source="0.0.0.0/0", protocol="6",
                tcp_options=oci.core.models.TcpOptions(destination_port_range=oci.core.models.PortRange(min=80, max=80)),
                description="HTTP"),
            oci.core.models.IngressSecurityRule(source="0.0.0.0/0", protocol="6",
                tcp_options=oci.core.models.TcpOptions(destination_port_range=oci.core.models.PortRange(min=443, max=443)),
                description="HTTPS"),
        ],
    )).data

    subnet = virtual_network_client.create_subnet(oci.core.models.CreateSubnetDetails(
        compartment_id=compartment_id, vcn_id=vcn_id, cidr_block="10.0.0.0/24",
        display_name="hermes-pub-subnet", dns_label="pub",
        prohibit_public_ip_on_vnic=False, route_table_id=rt.id, security_list_ids=[sl.id],
    )).data

    oci.wait_until(virtual_network_client, virtual_network_client.get_subnet(subnet.id), "lifecycle_state", "AVAILABLE")
    log(f"  ✅ VCN + subnet created")
    return subnet


def create_instance(compute_client, network_client, compartment_id, ad_name, image, subnet):
    """Launch ARM instance."""
    ssh_key = ""
    if os.path.exists(SSH_PUB_KEY):
        with open(SSH_PUB_KEY) as f:
            ssh_key = f.read().strip()
    else:
        log("  🔑 Tạo SSH key...")
        os.makedirs(os.path.expanduser("~/.ssh"), exist_ok=True)
        os.system("ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N '' -q")
        with open(SSH_PUB_KEY) as f:
            ssh_key = f.read().strip()

    log(f"  🚀 Launching ARM: {ad_name} ({VM_OCPUS} OCPU/{VM_MEMORY_GB}GB)...")
    try:
        instance = compute_client.launch_instance(oci.core.models.LaunchInstanceDetails(
            compartment_id=compartment_id,
            availability_domain=ad_name,
            display_name=VM_NAME,
            shape=VM_SHAPE,
            shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(
                ocpus=VM_OCPUS, memory_in_gbs=VM_MEMORY_GB,
            ),
            source_details=oci.core.models.InstanceSourceViaImageDetails(
                image_id=image.id, boot_volume_size_in_gbs=VM_BOOT_VOLUME_GB,
            ),
            create_vnic_details=oci.core.models.CreateVnicDetails(
                assign_public_ip=True, subnet_id=subnet.id,
            ),
            metadata={"ssh_authorized_keys": ssh_key},
        )).data

        log(f"  ✅ Instance created: {instance.id}")
        log(f"  ⏳ Đợi public IP...")
        oci.wait_until(compute_client, compute_client.get_instance(instance.id),
                       "lifecycle_state", "RUNNING", max_wait_seconds=180)

        vnics = compute_client.list_vnic_attachments(compartment_id, instance_id=instance.id).data
        public_ip = ""
        if vnics:
            vnic = network_client.get_vnic(vnics[0].vnic_id).data
            public_ip = vnic.public_ip or ""

        info = {
            "instance_id": instance.id,
            "public_ip": public_ip,
            "region": compute_client.base_client.config.get("region", ""),
            "ad": ad_name,
            "shape": VM_SHAPE, "ocpus": VM_OCPUS, "memory_gb": VM_MEMORY_GB,
            "ssh_user": "opc", "created_at": datetime.now().isoformat(),
        }
        with open(INFO_FILE, "w") as f:
            json.dump(info, f, indent=2)

        log(f"\n{'='*55}")
        log(f"  ✅✅✅ ARM INSTANCE CREATED! ✅✅✅")
        log(f"  Instance ID: {instance.id}")
        log(f"  Public IP:   {public_ip or '(đang cấp)'}")
        log(f"  SSH:         ssh -i ~/.ssh/id_rsa opc@{public_ip}")
        log(f"  Shape:       {VM_SHAPE} ({VM_OCPUS} OCPU / {VM_MEMORY_GB} GB)")
        log(f"  Info saved:  {INFO_FILE}")
        log(f"{'='*55}\n")
        return info

    except oci.exceptions.ServiceError as e:
        msg = str(e.message) if hasattr(e, 'message') and e.message else str(e)
        if any(x in msg for x in ["Out of capacity", "Out of host capacity", "host capacity"]):
            log(f"  ❌ Out of capacity. Thử lại sau (cron sẽ retry).")
        else:
            log(f"  ❌ Lỗi: {msg}")
        return None


def try_provision():
    """One pass: check capacity, create if available."""
    log(f"{'='*55}")
    log(f"  Oracle ARM Auto-Provision")
    log(f"  Home: ap-singapore-1 | Shape: {VM_SHAPE} {VM_OCPUS}O/{VM_MEMORY_GB}G")
    log(f"{'='*55}")

    compute_client, config = get_client()
    if not compute_client:
        return False

    compartment_id = config.get("tenancy", "")
    log(f"  Compartment: {compartment_id}")

    log(f"\n  Kiểm tra ARM capacity trong {config.get('region', '?')}:")
    available_ads = check_capacity(compute_client, compartment_id)

    if not available_ads:
        log("\n❌ Không có ARM capacity nào. Thử lại sau.")
        return False

    ad_name, image = available_ads[0]
    log(f"\n  Chọn {ad_name} với image {image.display_name}")

    network_client = oci.core.VirtualNetworkClient(compute_client.base_client.config)
    subnet = get_or_create_vcn(compute_client, network_client, compartment_id)
    if not subnet:
        log("  ❌ Không thể tạo VCN/subnet")
        return False

    result = create_instance(compute_client, network_client, compartment_id, ad_name, image, subnet)
    return result is not None


def main():
    parser = argparse.ArgumentParser(
        description="Oracle ARM Free Tier Auto-Provision",
    )
    parser.add_argument("--cron", action="store_true", help="Cron mode: 1 pass, log ra file")
    parser.add_argument("--wait", action="store_true", help="Retry mỗi 60s cho đến khi được")
    args = parser.parse_args()

    if args.cron:
        try_provision()
        # Always exit 0 — "out of capacity" is normal, not an error
        sys.exit(0)

    if args.wait:
        log("🔄 Chế độ wait: retry mỗi 60s...")
        attempt = 0
        while True:
            attempt += 1
            log(f"\n🔄 Attempt #{attempt}")
            if try_provision():
                log("✅ Done! Instance created.")
                break
            wait = 60
            log(f"  😴 Đợi {wait}s trước khi retry...\n")
            time.sleep(wait)
        return

    try_provision()


if __name__ == "__main__":
    main()
