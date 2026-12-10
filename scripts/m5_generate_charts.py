import csv
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
SEC_DB = BASE_DIR / "data" / "ucu_security_sim.db"
SLA_CSV = BASE_DIR / "data" / "ucc_5g_sla_results.csv"
OUT_DIR = BASE_DIR / "screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_charts():
    # Chart 1: UCU ACL/IPS decisions from SQLite
    if SEC_DB.exists():
        conn = sqlite3.connect(SEC_DB)
        counts = conn.execute(
            "SELECT decision, COUNT(*) FROM security_logs GROUP BY decision"
        ).fetchall()
        conn.close()

        if counts:
            labels = [c[0] for c in counts]
            values = [c[1] for c in counts]
            plt.figure(figsize=(7.5, 4.2))
            plt.bar(labels, values, color=["#2563EB", "#DC2626", "#D97706"])
            plt.title("UCU Simulated Flow Decisions (NAC + ACL + IPS)")
            plt.ylabel("Number of Tested Flows")
            plt.xticks(rotation=15, ha="right")
            plt.tight_layout()
            plt.savefig(OUT_DIR / "m5_ucu_flow_decisions.png", dpi=180)
            plt.close()

    # Chart 2: UCC 5G Slice Average Latency from CSV
    if SLA_CSV.exists():
        with open(SLA_CSV, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        primary_rows = [r for r in rows if r["link_state"] == "PRIMARY_LINK"]
        if primary_rows:
            slices = [f"{r['slice_id']}\n({r['slice_type']})" for r in primary_rows]
            avgs = [float(r["avg_latency_ms"]) for r in primary_rows]
            plt.figure(figsize=(7.5, 4.2))
            plt.bar(slices, avgs, color=["#059669", "#0284C7", "#7C3AED"])
            plt.title("UCC 5G Slice Average Latency (Primary Link)")
            plt.ylabel("Average Latency (ms)")
            plt.tight_layout()
            plt.savefig(OUT_DIR / "m5_ucc_5g_latency.png", dpi=180)
            plt.close()

    print("Charts saved to:", OUT_DIR)


if __name__ == "__main__":
    make_charts()