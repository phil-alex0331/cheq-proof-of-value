```markdown
# CHEQ Proof of Value — Setup & Overview

This project demonstrates an **end-to-end bot mitigation system** with a strong focus on **business proof of value**.

It simulates how a real customer security platform:

- ingests traffic
- detects malicious behavior
- remediates confirmed threats automatically
- visualizes value for Customer Success and Sales Engineering

---

## What This Project Demonstrates

- Automated bot detection using behavioral signals
- Risk scoring and verdicts (Valid / Suspicious / Bot)
- Unattended remediation automation
- Cost savings estimation (CPC-based)
- Proof-of-Value dashboard for non-technical stakeholders
- Clean separation between backend enforcement and frontend visibility

---

## Repository Structure
```

CHEQProject/
│
├── backend/
│ ├── fetch_csv.py
│ ├── detect_bots.py
│ ├── remediate_bots.py
│ ├── run_pipeline.py
│ ├── config.py
│ ├── requirements.txt
│ ├── sample-traffic-data.csv
│ ├── processed_sessions.json
│ └── blocked_ips.json
│
├── frontend/
│ ├── public/
│ │ ├── processed_sessions.json
│ │ └── blocked_ips.json
│ ├── src/
│ │ ├── App.jsx
│ │ └── ProofOfValueDashboard.jsx
│ ├── index.html
│ └── package.json
│
├── venv/
└── README.md

````

---

## Detection Logic (Summary)

Traffic is analyzed at the **session level** using rule-based heuristics:

- High request velocity from the same IP within a short time window
- Impossible behavior patterns (e.g., form submission with zero time on page)
- Known bot or scraper user-agent signatures
- Requests originating from blocklisted geographies

Each signal contributes to a **weighted risk score (0–100)**, which determines the final verdict:

- **Valid**
- **Suspicious**
- **Bot**

This approach prioritizes **explainability and fast iteration**, which are critical for Proof-of-Value engagements.

---

## Quick Start

> Note: The backend pipeline must be executed before starting the frontend.

### Python requirement

**Python 3.11**

---

### Backend — Run Full Pipeline (Recommended)

The entire backend flow can be executed with a single command:

```bash
python -m backend.run_pipeline
````

This performs:

1. Traffic ingestion
2. Bot detection and scoring
3. Remediation of confirmed threats

and produces:

- `processed_sessions.json`
- `blocked_ips.json`

---

### Backend — Manual Execution (Optional)

```bash
python -m backend.fetch_csv
python -m backend.detect_bots
python -m backend.remediate_bots
```

---

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the URL shown in the terminal (usually `http://localhost:5173`).

---

## Backend Setup

### Create and activate a virtual environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

Verify:

```bash
python --version
```

Expected:

```
Python 3.11.x
```

---

### Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

---

## Frontend Setup

### Copy backend outputs to the frontend

```bash
cp ../backend/processed_sessions.json public/
cp ../backend/blocked_ips.json public/
```

---

## Dashboard Overview

The Proof of Value dashboard displays:

- Total Traffic Analyzed
- Estimated Money Saved (based on $5 CPC)
- Total Blocked IPs
- Fake Form Fills Blocked
- Valid vs Malicious Traffic visualization
- Recent Mitigated Threats

---

## Data Flow

```
Traffic CSV
   ↓
fetch_csv.py
   ↓
detect_bots.py
   ↓
processed_sessions.json
   ↓
remediate_bots.py
   ↓
blocked_ips.json
   ↓
Frontend Dashboard
```

---

## Design Notes

- Backend and frontend are intentionally separated
- JSON files act as a contract between systems
- In production, these would be replaced with APIs
- Automation is designed to run unattended

---

## Troubleshooting

### Blank dashboard

- Ensure JSON files exist in `frontend/public/`
- Hard refresh the browser

### NumPy / pandas import errors

- Ensure the virtual environment is activated
- Ensure Python 3.11 is being used

### npm permission errors

- Avoid running `npm` with `sudo`
- Ensure `~/.npm` is owned by your user

```

```
