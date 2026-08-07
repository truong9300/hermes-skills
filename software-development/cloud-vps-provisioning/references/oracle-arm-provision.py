#!/usr/bin/env python3
"""
Oracle Cloud ARM Free Tier Auto-Provision script.
Run periodically (every 10-15 minutes) to detect when ARM capacity opens up.

Usage:
  python3 oracle-arm-provision.py                    # Single pass
  python3 oracle-arm-provision.py --cron             # Cron mode
  python3 oracle-arm-provision.py --cron --wait      # Retry every 60s
"""

import argparse, json, os, sys, time
from datetime import datetime
try:
    import oci
except ImportError:
    print("Install: pip install oci")
    sys.exit(1)

LOG_FILE = os.path.expanduser("~/.oracle-arm-provision.log")
INFO_FILE = os.path.expanduser("~/.oracle-arm-info.json")
SSH_PUB = os.path.expanduser("~/.ssh/id_rsa.pub")

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f: f.write(f"[{ts}] {msg}\n")
    print(f"[{ts}] {msg}")

def try_provision():
    log("=== ARM Auto-Provision ===")
    config = oci.config.from_file()
    comp_id = config["tenancy"]
    compute = oci.core.ComputeClient(config)
    network = oci.core.VirtualNetworkClient(config)
    identity = oci.identity.IdentityClient(config)

    # AD
    ads = identity.list_availability_domains(comp_id).data
    if not ads: log("No ADs"); return False
    ad = ads[0].name

    # ARM image
    images = compute.list_images(comp_id, operating_system="Oracle Linux",
        shape="VM.Standard.A1.Flex", sort_by="TIMECREATED", sort_order="DESC").data
    if not images: log("No ARM image"); return False
    image = images[0]

    # Subnet
    vcns = network.list_vcns(comp_id).data
    if not vcns: log("No VCN"); return False
    subnet_id = network.list_subnets(comp_id, vcn_id=vcns[0].id).data[0].id

    # SSH key
    if not os.path.exists(SSH_PUB):
        os.system('ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N "" -q')
    with open(SSH_PUB) as f: ssh_key = f.read().strip()

    log(f"Creating 1 OCPU/6GB ARM in {ad}...")
    try:
        inst = compute.launch_instance(oci.core.models.LaunchInstanceDetails(
            compartment_id=comp_id, availability_domain=ad,
            display_name="arm-free", shape="VM.Standard.A1.Flex",
            shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(
                ocpus=1, memory_in_gbs=6),
            source_details=oci.core.models.InstanceSourceViaImageDetails(
                image_id=image.id),
            create_vnic_details=oci.core.models.CreateVnicDetails(
                assign_public_ip=True, subnet_id=subnet_id),
            metadata={"ssh_authorized_keys": ssh_key},
        )).data
        log(f"✅ CREATED: {inst.id}")

        vnics = compute.list_vnic_attachments(comp_id, instance_id=inst.id).data
        ip = ""
        if vnics:
            vnic = network.get_vnic(vnics[0].vnic_id).data
            ip = vnic.public_ip or ""
        info = {"id": inst.id, "ip": ip, "time": datetime.now().isoformat()}
        with open(INFO_FILE, "w") as f: json.dump(info, f, indent=2)
        log(f"IP: {ip}  SSH: ssh -i ~/.ssh/id_rsa opc@{ip}")
        return True
    except oci.exceptions.ServiceError as e:
        msg = str(e.message) if hasattr(e, "message") else str(e)
        log(f"❌ {msg}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cron", action="store_true")
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()

    if args.cron:
        try_provision()
        sys.exit(0)  # Always exit 0 — "out of capacity" is normal
    if args.wait:
        while True:
            if try_provision(): break
            time.sleep(60)
    else:
        try_provision()
