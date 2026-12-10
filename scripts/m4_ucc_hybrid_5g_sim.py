import csv
import random
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "ucc_hybrid_5g.db"
CSV_PATH = BASE_DIR / "data" / "ucc_5g_sla_results.csv"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def run_m4():
    random.seed(42)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE slices (
        slice_id TEXT PRIMARY KEY,
        slice_type TEXT NOT NULL,
        max_latency_ms REAL NOT NULL,
        min_reliability REAL NOT NULL,
        target_path TEXT NOT NULL
    );

    CREATE TABLE telemetry (
        sample_id INTEGER PRIMARY KEY AUTOINCREMENT,
        slice_id TEXT NOT NULL,
        link_state TEXT NOT NULL,
        latency_ms REAL NOT NULL,
        reliability REAL NOT NULL,
        sla_met INTEGER NOT NULL
    );

    INSERT INTO slices VALUES
        ('SLICE-GOV-01', 'URLLC', 10.0,  99.999, 'Local_MEC_UPF -> OnPrem_SpineLeaf'),
        ('SLICE-CIT-02', 'eMBB',  45.0,  99.900, '5G_Core_UPF -> PublicCloud_VPC'),
        ('SLICE-IOT-03', 'mMTC',  150.0, 99.500, 'Regional_GW -> Cloud_Telemetry');
    """)

    profiles = [
        ("SLICE-GOV-01", "PRIMARY_LINK",    (5.2, 9.4),   (99.9991, 99.9998), 10.0,  99.999),
        ("SLICE-GOV-01", "BACKUP_IPSEC_LO", (6.5, 9.8),   (99.9990, 99.9996), 10.0,  99.999),
        ("SLICE-CIT-02", "PRIMARY_LINK",    (22.0, 41.0), (99.9200, 99.9800), 45.0,  99.900),
        ("SLICE-CIT-02", "BACKUP_IPSEC_LO", (28.0, 44.0), (99.9100, 99.9600), 45.0,  99.900),
        ("SLICE-IOT-03", "PRIMARY_LINK",    (65.0, 125.0),(99.6000, 99.9000), 150.0, 99.500),
    ]

    for sid, state, lat_rng, rel_rng, max_lat, min_rel in profiles:
        for _ in range(40):
            lat = round(random.uniform(*lat_rng), 2)
            rel = round(random.uniform(*rel_rng), 4)
            met = 1 if (lat <= max_lat and rel >= min_rel) else 0
            cur.execute(
                "INSERT INTO telemetry (slice_id, link_state, latency_ms, reliability, sla_met) VALUES (?, ?, ?, ?, ?)",
                (sid, state, lat, rel, met),
            )

    conn.commit()

    summary = cur.execute("""
        SELECT t.slice_id, s.slice_type, t.link_state,
               ROUND(AVG(t.latency_ms), 2) AS avg_lat,
               ROUND(MAX(t.latency_ms), 2) AS max_lat,
               ROUND(AVG(t.sla_met) * 100, 1) AS sla_pass_pct,
               s.target_path
        FROM telemetry t
        JOIN slices s ON t.slice_id = s.slice_id
        GROUP BY t.slice_id, t.link_state
    """).fetchall()

    print("=== M4: UCC 5G Slice SLA & Failover Simulation ===")
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["slice_id", "slice_type", "link_state", "avg_latency_ms", "max_latency_ms", "sla_pass_pct", "target_path"])
        for row in summary:
            writer.writerow(row)
            print(f"{row[0]} ({row[1]:5s}) [{row[2]:15s}] | Avg: {row[3]:6.2f}ms | Max: {row[4]:6.2f}ms | Pass: {row[5]:5.1f}% | {row[6]}")

    conn.close()


if __name__ == "__main__":
    run_m4()