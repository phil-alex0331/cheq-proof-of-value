from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

import json
from pathlib import Path

# -----------------------
# Configuration
# -----------------------

INPUT_FILE = "processed_sessions.json"
BLOCKLIST_FILE = "blocked_ips.json"
CPC = 5.00  # dollars per click
BOT_THRESHOLD = 80  # risk_score > 80 is a confirmed bot

# -----------------------
# Load Helpers
# -----------------------

def load_sessions(path: str):
    with open(path, "r") as f:
        return json.load(f)


def load_blocked_ips(path: str):
    if not Path(path).exists():
        return set()
    with open(path, "r") as f:
        return set(json.load(f))


def save_blocked_ips(path: str, ips: set):
    with open(path, "w") as f:
        json.dump(sorted(ips), f, indent=2)

# -----------------------
# Remediation Logic
# -----------------------

def remediate():
    sessions = load_sessions(INPUT_FILE)
    blocked_ips = load_blocked_ips(BLOCKLIST_FILE)

    new_blocked_ips = set()
    saved_spend = 0.0

    for event in sessions:
        if event["risk_score"] > BOT_THRESHOLD:
            ip = event["ip_address"]

            # Block IP (simulate firewall update)
            if ip not in blocked_ips:
                new_blocked_ips.add(ip)

            # Saved spend = clicks * CPC
            saved_spend += event.get("clicks", 0) * CPC

    # Update blocklist
    all_blocked_ips = blocked_ips.union(new_blocked_ips)
    save_blocked_ips(BLOCKLIST_FILE, all_blocked_ips)

    # -----------------------
    # Reporting
    # -----------------------

    print("\nRemediation Summary")
    print("--------------------")
    print(f"Confirmed bot IPs found: {len(new_blocked_ips)}")
    print(f"Total blocked IPs:       {len(all_blocked_ips)}")
    print(f"Estimated saved spend:   ${saved_spend:,.2f}")

    if new_blocked_ips:
        print("\nNewly blocked IPs:")
        for ip in sorted(new_blocked_ips):
            print(f" - {ip}")
    else:
        print("\nNo new IPs to block this run.")


if __name__ == "__main__":
    remediate()
