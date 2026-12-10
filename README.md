# UCU & UCC Advanced Computer Networks Take-Home Exam (Advent 2026)

**Course:** Advanced Computer Networks (Master of Information Technology)  
**Institution:** Uganda Christian University (UCU)  
**Case Studies:**
- **Project 1:** UCU Multi-Campus Network Security & Architecture (Kampala, Mbale, Gulu)
- **Project 2:** Uganda Communications Commission (UCC) Hybrid Cloud, Data Centre, WLAN & 5G/6G Infrastructure

## Folder Structure
- `scripts/m1_vulnerability_audit.py` — Milestone 1: Flat network reachability & vulnerability simulation (SQLite)
- `scripts/m2_vlan_subnet_validator.py` — Milestone 2: VLAN & VXLAN subnet validation using Python `ipaddress` + SQLite
- `scripts/m3_nac_firewall_ips_sim.py` — Milestone 3: 802.1X NAC admission, NGFW ACLs & IPS quarantine simulation
- `scripts/m4_ucc_hybrid_5g_sim.py` — Milestone 4: UCC 5G slice SLA evaluation & hybrid link failover simulation
- `scripts/m5_generate_charts.py` — Milestone 5: Generates summary charts from SQLite/CSV outputs into `screenshots/`
- `data/` — SQLite databases and exported CSV simulation outputs
- `screenshots/` — Terminal outputs and generated charts for the Word report appendix

## How to Run (from `ucu_ucc_network_exam/`)

python scripts/m1_vulnerability_audit.py
python scripts/m2_vlan_subnet_validator.py
python scripts/m3_nac_firewall_ips_sim.py
python scripts/m4_ucc_hybrid_5g_sim.py
python scripts/m5_generate_charts.py