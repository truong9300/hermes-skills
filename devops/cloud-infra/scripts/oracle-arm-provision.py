#!/usr/bin/env python3
"""
Oracle ARM Free Tier Auto-Provision
====================================
Check ARM capacity + auto-create VM.Standard.A1.Flex instance.
Cron mode: silent exit 0 on 'out of capacity' (no false alerts).

Usage:
  python3 oracle-arm-provision.py                        # Interactive
  python3 oracle-arm-provision.py --list-regions          # Check capacity
  python3 oracle-arm-provision.py --cron                  # Cron mode
  python3 oracle-arm-provision.py --wait                  # Retry 60s
  python3 oracle-arm-provision.py --ocpus 1 --memory 6    # 1 OCPU variant
"""

import argparse, json, os, sys, time
from datetime import datetime
try:
    import oci
except ImportError:
    print("pip install oci"); sys.exit(1)

LOG_FILE = os.path.expanduser("~/.oracle-arm-provision.log")
INFO_FILE = os.path.expanduser("~/.oracle-arm-info.json")
SSH_PUB_KEY = os.path.expanduser("~/.ssh/id_rsa.pub")
VM_NAME, VM_SHAPE, VM_OCPUS, VM_MEMORY_GB, VM_BOOT_VOLUME_GB = (
    "hermes-arm", "VM.Standard.A1.Flex", 2, 12, 100)

def log(msg):
    t = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    l = f"[{t}] {msg}"
    with open(LOG_FILE, "a") as f: f.write(l + "\n")
    print(l)

def get_client():
    try:
        c = oci.config.from_file()
        return oci.core.ComputeClient(c), oci.core.VirtualNetworkClient(c), c
    except Exception as e:
        log(f"Config error: {e}"); return None, None, None

def check_capacity(compute, compartment):
    """Check ARM availability per AD. Returns [(ad, image)]."""
    identity = oci.identity.IdentityClient(compute.base_client.config)
    ads = identity.list_availability_domains(compartment).data
    results = []
    for ad in ads:
        try:
            shapes = compute.list_shapes(compartment, availability_domain=ad.name).data
            if any("A1.Flex" in s.shape for s in shapes):
                images = compute.list_images(compartment, operating_system="Oracle Linux",
                    shape=VM_SHAPE, sort_by="TIMECREATED", sort_order="DESC").data
                if images:
                    results.append((ad.name, images[0]))
                    log(f"  {ad.name}: ARM available!")
                else:
                    log(f"  {ad.name}: No compatible image")
            else:
                log(f"  {ad.name}: No A1.Flex shape")
        except oci.exceptions.ServiceError as e:
            log(f"  {ad.name}: {e.message}")
    return results

def ensure_network(network, compartment):
    """Get or create VCN + subnet."""
    for vcn in network.list_vcns(compartment).data:
        if "hermes" in vcn.display_name.lower() or "free" in vcn.display_name.lower():
            subnets = network.list_subnets(compartment, vcn_id=vcn.id).data
            if subnets: return subnets[0]
    log("  Creating VCN...")
    vcn = network.create_vcn(oci.core.models.CreateVcnDetails(
        compartment_id=compartment, cidr_block="10.0.0.0/16",
        display_name="hermes-free-vcn", dns_label="hermes")).data
    oci.wait_until(network, network.get_vcn(vcn.id), "lifecycle_state", "AVAILABLE")
    ig = network.create_internet_gateway(oci.core.models.CreateInternetGatewayDetails(
        compartment_id=compartment, vcn_id=vcn.id, is_enabled=True, display_name="hermes-igw")).data
    rt = network.create_route_table(oci.core.models.CreateRouteTableDetails(
        compartment_id=compartment, vcn_id=vcn.id, display_name="hermes-rt",
        route_rules=[oci.core.models.RouteRule(destination="0.0.0.0/0", network_entity_id=ig.id)])).data
    sl = network.create_security_list(oci.core.models.CreateSecurityListDetails(
        compartment_id=compartment, vcn_id=vcn.id, display_name="hermes-sl",
        egress_security_rules=[oci.core.models.EgressSecurityRule(destination="0.0.0.0/0", protocol="all")],
        ingress_security_rules=[oci.core.models.IngressSecurityRule(source="0.0.0.0/0", protocol="6",
            tcp_options=oci.core.models.TcpOptions(destination_port_range=oci.core.models.PortRange(min=22, max=22)))]),
    ).data
    subnet = network.create_subnet(oci.core.models.CreateSubnetDetails(
        compartment_id=compartment, vcn_id=vcn.id, cidr_block="10.0.0.0/24",
        display_name="hermes-pub-subnet", dns_label="pub",
        prohibit_public_ip_on_vnic=False, route_table_id=rt.id, security_list_ids=[sl.id])).data
    oci.wait_until(network, network.get_subnet(subnet.id), "lifecycle_state", "AVAILABLE")
    log("  VCN ready")
    return subnet

def launch(compute, network, compartment, ad_name, image, subnet):
    ssh_key = ""
    if os.path.exists(SSH_PUB_KEY):
        with open(SSH_PUB_KEY) as f: ssh_key = f.read().strip()
    else:
        os.makedirs(os.path.expanduser("~/.ssh"), exist_ok=True)
        os.system("ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N '' -q")
        with open(SSH_PUB_KEY) as f: ssh_key = f.read().strip()
    log(f"  Launching {VM_SHAPE} {VM_OCPUS}O/{VM_MEMORY_GB}G...")
    try:
        inst = compute.launch_instance(oci.core.models.LaunchInstanceDetails(
            compartment_id=compartment, availability_domain=ad_name,
            display_name=VM_NAME, shape=VM_SHAPE,
            shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(ocpus=VM_OCPUS, memory_in_gbs=VM_MEMORY_GB),
            source_details=oci.core.models.InstanceSourceViaImageDetails(image_id=image.id, boot_volume_size_in_gbs=VM_BOOT_VOLUME_GB),
            create_vnic_details=oci.core.models.CreateVnicDetails(assign_public_ip=True, subnet_id=subnet.id),
            metadata={"ssh_authorized_keys": ssh_key})).data
        log(f"  Instance: {inst.id}")
        oci.wait_until(compute, compute.get_instance(inst.id), "lifecycle_state", "RUNNING", max_wait_seconds=180)
        vnics = compute.list_vnic_attachments(compartment, instance_id=inst.id).data
        pub_ip = network.get_vnic(vnics[0].vnic_id).data.public_ip if vnics else ""
        info = {"instance_id": inst.id, "public_ip": pub_ip, "region": "ap-singapore-1",
                "ad": ad_name, "ocpus": VM_OCPUS, "memory_gb": VM_MEMORY_GB, "ssh_user": "opc"}
        with open(INFO_FILE, "w") as f: json.dump(info, f, indent=2)
        log(f"\n{'='*50}\n  SUCCESS! ssh opc@{pub_ip}\n{'='*50}")
        return info
    except oci.exceptions.ServiceError as e:
        m = str(e.message) if hasattr(e, 'message') and e.message else str(e)
        if "capacity" in m.lower(): log("  Out of capacity. Retry later.")
        else: log(f"  Error: {m}")
        return None

def try_provision():
    log(f"{'='*50}")
    log(f"  Oracle ARM | {VM_SHAPE} {VM_OCPUS}O/{VM_MEMORY_GB}G")
    log(f"{'='*50}")
    compute, network, config = get_client()
    if not compute: return False
    comp = config.get("tenancy", "")
    log(f"  Compartment: {comp}")
    ads = check_capacity(compute, comp)
    if not ads: log("  No capacity."); return False
    ad, img = ads[0]
    subnet = ensure_network(network, comp)
    if not subnet: return False
    return launch(compute, network, comp, ad, img, subnet) is not None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cron", action="store_true")
    p.add_argument("--wait", action="store_true")
    p.add_argument("--ocpus", type=int, default=2)
    p.add_argument("--memory", type=int, default=12)
    args = p.parse_args()
    global VM_OCPUS, VM_MEMORY_GB
    VM_OCPUS, VM_MEMORY_GB = args.ocpus, args.memory
    if args.cron: try_provision(); sys.exit(0)
    if args.wait:
        while True:
            if try_provision(): break
            time.sleep(60)
        return
    try_provision()

if __name__ == "__main__":
    main()
