import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "ucu_security_sim.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def run_m3():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE acl_rules (
        rule_id INTEGER PRIMARY KEY,
        src_vlan INTEGER NOT NULL,
        dst_vlan INTEGER NOT NULL,
        service TEXT NOT NULL,
        action TEXT NOT NULL
    );

    CREATE TABLE endpoints (
        mac_addr TEXT PRIMARY KEY,
        device_type TEXT NOT NULL,
        auth_method TEXT NOT NULL,
        posture TEXT NOT NULL,
        assigned_vlan INTEGER NOT NULL
    );

    CREATE TABLE security_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        mac_addr TEXT NOT NULL,
        src_vlan INTEGER NOT NULL,
        dst_vlan INTEGER NOT NULL,
        service TEXT NOT NULL,
        decision TEXT NOT NULL,
        severity TEXT NOT NULL
    );

    INSERT INTO acl_rules (src_vlan, dst_vlan, service, action) VALUES
        (10, 100, 'ERP_HTTPS',     'ALLOW'),
        (20, 100, 'LMS_HTTPS',     'ALLOW'),
        (30, 100, 'LMS_HTTPS',     'ALLOW'),
        (40, 100, 'RESEARCH_SFTP', 'ALLOW'),
        (60, 0,   'FILTERED_WEB',  'ALLOW'),
        (70, 0,   'ONBOARD_PORTAL','ALLOW'),
        (99, 100, 'SSH_MGMT',      'ALLOW');

    INSERT INTO endpoints VALUES
        ('00:11:22:33:44:01', 'Staff_Laptop',      '802.1X_EAP_TLS', 'COMPLIANT',     20),
        ('00:11:22:33:44:02', 'Unknown_Laptop',    'MAB_FALLBACK',   'UNREGISTERED',  70),
        ('00:11:22:33:44:03', 'Visitor_Phone',     'CAPTIVE_PORTAL', 'GUEST',         60),
        ('00:11:22:33:44:04', 'Lab_Workstation',   '802.1X_PEAP',    'COMPLIANT',     30),
        ('00:11:22:33:44:05', 'NetAdmin_Workstn',  '802.1X_MFA',     'PRIVILEGED_OK', 99);
    """)

    def test_flow(mac, dst_vlan, service):
        row = cur.execute("SELECT assigned_vlan, posture FROM endpoints WHERE mac_addr = ?", (mac,)).fetchone()
        src_vlan, posture = row
        if src_vlan == 80 or posture == "INFECTED":
            decision, sev = "QUARANTINE_DROP", "High"
        else:
            rule = cur.execute(
                "SELECT action FROM acl_rules WHERE src_vlan = ? AND dst_vlan = ? AND service = ?",
                (src_vlan, dst_vlan, service),
            ).fetchone()
            if rule:
                decision, sev = rule[0], "Low"
            else:
                decision, sev = "DENY_DEFAULT", "Medium"

        cur.execute(
            "INSERT INTO security_logs (mac_addr, src_vlan, dst_vlan, service, decision, severity) VALUES (?, ?, ?, ?, ?, ?)",
            (mac, src_vlan, dst_vlan, service, decision, sev),
        )
        return decision

    print("=== M3: UCU NAC Admission, Firewall ACLs & IPS Quarantine ===")
    print("1. Staff -> LMS:", test_flow("00:11:22:33:44:01", 100, "LMS_HTTPS"))
    print("2. Unregistered -> Core DB:", test_flow("00:11:22:33:44:02", 100, "ERP_HTTPS"))
    print("3. Guest -> Admin VLAN:", test_flow("00:11:22:33:44:03", 10, "SSH_MGMT"))
    print("4a. Lab PC -> LMS (Before IPS):", test_flow("00:11:22:33:44:04", 100, "LMS_HTTPS"))

    # IPS detects C2 malware signature -> RADIUS CoA moves Lab PC to VLAN 80 (Quarantine)
    cur.execute(
        "UPDATE endpoints SET assigned_vlan = 80, posture = 'INFECTED' WHERE mac_addr = '00:11:22:33:44:04'"
    )
    print("4b. Lab PC -> LMS (After IPS CoA VLAN 80):", test_flow("00:11:22:33:44:04", 100, "LMS_HTTPS"))
    print("5. Admin -> Core SSH:", test_flow("00:11:22:33:44:05", 100, "SSH_MGMT"))

    conn.commit()
    print("\n--- Recorded Security Logs ---")
    for log in cur.execute("SELECT log_id, mac_addr, src_vlan, dst_vlan, service, decision, severity FROM security_logs"):
        print(log)
    conn.close()


if __name__ == "__main__":
    run_m3()