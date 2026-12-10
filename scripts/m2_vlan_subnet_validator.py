import ipaddress
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "network_design.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def run_m2():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE vlans (
        vlan_id INTEGER PRIMARY KEY,
        zone_name TEXT NOT NULL,
        cidr TEXT NOT NULL,
        required_hosts INTEGER NOT NULL
    );

    CREATE TABLE vxlan_vnis (
        vni INTEGER PRIMARY KEY,
        service_name TEXT NOT NULL,
        subnet_cidr TEXT NOT NULL
    );

    INSERT INTO vlans VALUES
        (10,  'Administration',   '10.10.10.0/24', 120),
        (20,  'Academic_Staff',   '10.10.20.0/23', 350),
        (30,  'Computer_Labs',    '10.10.30.0/23', 300),
        (40,  'Research_Centres', '10.10.40.0/24', 150),
        (50,  'Student_Dorms',    '10.10.48.0/22', 900),
        (60,  'Guest_WiFi',       '10.10.60.0/22', 600),
        (70,  'NAC_Onboarding',   '10.10.70.0/24', 100),
        (80,  'NAC_Quarantine',   '10.10.80.0/24', 100),
        (99,  'OOB_Management',   '10.10.99.0/24', 80),
        (100, 'Core_Servers',     '10.10.100.0/24',120);

    INSERT INTO vxlan_vnis VALUES
        (10010, 'UCC_Digital_ID_Overlay', '172.20.10.0/24'),
        (10020, 'UCC_ePayments_Overlay',    '172.20.20.0/24'),
        (10030, 'UCC_DocMgmt_Overlay',    '172.20.30.0/24');
    """)

    ucu_supernet = ipaddress.ip_network("10.10.0.0/16")
    rows = cur.execute("SELECT vlan_id, zone_name, cidr, required_hosts FROM vlans").fetchall()
    parsed = [(vid, name, ipaddress.ip_network(cidr, strict=True), req) for vid, name, cidr, req in rows]

    print("=== M2: UCU VLAN & Subnet Validation ===")
    for i, (vid, name, net, req) in enumerate(parsed):
        in_supernet = net.subnet_of(ucu_supernet)
        usable_hosts = max(net.num_addresses - 2, 0)
        has_capacity = usable_hosts >= req
        overlaps_any = any(
            net.overlaps(other_net) for j, (_, _, other_net, _) in enumerate(parsed) if i != j
        )
        status = "PASS" if (in_supernet and has_capacity and not overlaps_any) else "FAIL"
        print(
            f"VLAN {vid:3d} | {name:17s} | {str(net):15s} | "
            f"Usable: {usable_hosts:4d} (Req: {req:3d}) | Overlap: {str(overlaps_any):5s} | {status}"
        )

    print("\n=== M2: UCC Data Centre VXLAN VNI Check ===")
    for vni, svc, cidr in cur.execute("SELECT vni, service_name, subnet_cidr FROM vxlan_vnis"):
        v_net = ipaddress.ip_network(cidr, strict=True)
        print(f"VNI {vni} | {svc:24s} | {v_net} | Hosts: {v_net.num_addresses - 2}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    run_m2()