# 🌱 Autonomous Vertical Farming & CEA AIOps Platform

[![Architecture](https://img.shields.io/badge/Architecture-Hybrid_Edge--Cloud-10b981?style=for-the-badge)]()
[![Security](https://img.shields.io/badge/Security-Zero--Trust_OT%2FIT-06b6d4?style=for-the-badge)]()
[![DevSecOps](https://img.shields.io/badge/DevSecOps-GitOps_%7C_ArgoCD_%7C_Trivy-f59e0b?style=for-the-badge)]()
[![Compliance](https://img.shields.io/badge/Compliance-HACCP_%7C_GlobalG.A.P.-ec4899?style=for-the-badge)]()

An industry-ready, end-to-end **AIOps & Controlled Environment Agriculture (CEA)** reference architecture and working Edge-AI prototype. Designed to bridge **Operational Technology (PLCs, Industrial Sensors, Robotics)** with **Cloud-Native AI, DevSecOps, Zero-Trust Security, and Automated Food Safety Compliance**.

---

## 🎯 Business Impact & Key Metrics

| Metric | Target Outcome | Engineering Mechanism |
| :--- | :--- | :--- |
| **Water Conservation** | **90–95% Savings** | Closed-loop hydroponic fertigation driven by real-time pH, EC, and DO feedback loops. |
| **Energy Optimization** | **30–40% Cost Reduction** | Utility tariff-aware peak shaving & Model Predictive Control (MPC) for LEDs and HVAC. |
| **System Availability** | **99.9% Uptime SLA** | Local K3s Edge AI inference + SQLite Store-and-Forward buffering during WAN outages. |
| **Regulatory Compliance** | **100% Audit Readiness** | Seed-to-shelf Digital Twin QR traceability aligned with HACCP, ISO 22000 & GlobalG.A.P. |

---

## 🏗️ System Architecture & Trust Boundaries

The platform enforces a **3-Tier Hybrid Edge-Cloud Topology** to guarantee deterministic safety at the hardware level, low-latency AI inference at the farm edge, and elastic scalability in the cloud:

1. **Trust Boundary 1 — Air-Gapped OT Field (`VLAN 10`):**
   * **Components:** Industrial Master PLC, Environmental Sensors (Temp, RH, CO₂, VPD, PPFD), Fertigation Probes (pH, EC, DO), Peristaltic Dosing Pumps, HVAC, LED Dimmers, and AMR/Gantry Vision Scanners.
   * **Protocols:** RS-485 / Modbus RTU & TCP, 4–20mA analog loops.
   * **Justification:** Completely isolated from public internet access; hardwired PLC safety interlocks protect crops even if all IT/AI servers fail.

2. **Trust Boundary 2 — On-Premise Edge DMZ (`VLAN 20`):**
   * **Components:** NVIDIA Jetson Edge AI Nodes, K3s Lightweight Kubernetes, ThingsBoard Edge, EMQX MQTT Broker, Local SQLite Offline Failover Buffer.
   * **Protocols:** OPC-UA, MQTT over Mutual TLS (`mTLS 1.3`).
   * **Justification:** Processes high-resolution plant imagery locally (saving ~95% WAN bandwidth) and ensures autonomous farm operation during internet disconnects.

3. **Trust Boundary 3 — Enterprise Cloud (`AWS EKS / GCP GKE`):**
   * **Components:** Apache Kafka, TimescaleDB, MinIO (S3), PyTorch/YOLOv8 Training, MLflow, ArgoCD (GitOps), Trivy Vulnerability Scanner, Prometheus/Grafana, and SAP/Odoo ERP Connectors.
   * **Protocols:** WireGuard VPN + gRPC / REST.
   * **Justification:** Handles multi-site fleet orchestration, deep learning model retraining, automated compliance reporting, and B2B supply chain integration.

---

## 🛠️ Tech Stack

* **OT & Industrial Edge:** Industrial PLCs, Modbus TCP, OPC-UA, MQTT (EMQX), ThingsBoard Edge, Node-RED, NVIDIA Jetson, SQLite
* **Data Engineering & AI/ML:** Apache Kafka, TimescaleDB, PostgreSQL, MinIO (S3), PyTorch, TensorFlow, YOLOv8, Prophet, MLflow
* **Cloud, DevSecOps & AIOps:** Docker, Kubernetes (K3s / EKS), Terraform, GitHub Actions, ArgoCD, Trivy, HashiCorp Vault, Prometheus, Grafana
* **Security & Governance:** X.509 Certificates, mTLS 1.3, WireGuard VPN, IEC 62443, NIST CSF, HACCP, ISO 22000, GlobalG.A.P.

---

## 🚀 Quick Start: Local Live Demonstration

Run the **Phase-1 Edge AIOps Prototype** locally on your machine to simulate a live vertical farm grow rack, observe real-time VPD/climate anomaly detection, test automated self-healing commands, and verify offline SQLite failover.

### 1. Prerequisites
* **Docker & Docker Compose**
* **Python 3.10+**

### 2. Repository Structure
```text
vertical-farm-aiops/
├── docker-compose.yml          # EMQX MQTT Broker, TimescaleDB, and Grafana
├── requirements.txt            # Python dependencies (paho-mqtt, psycopg2, numpy)
├── sensor_simulator.py         # Virtual Grow Rack PLC & Anomaly Injector
├── aiops_engine.py             # Edge AI Anomaly Detection & Self-Healing Controller
└── README.md                   # Project Documentation
```

### 3. Spin Up Infrastructure & Run Simulation
```bash
# 1. Start MQTT Broker (EMQX), TimescaleDB, and Grafana
docker-compose up -d

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Start the Edge AIOps Intelligence & Self-Healing Engine (Terminal 1)
python aiops_engine.py

# 4. Start the Virtual Vertical Farm PLC Simulator (Terminal 2)
python sensor_simulator.py
```

### 4. Interactive Demo Scenarios to Showcase
* **Real-Time Telemetry & VPD Calculation:** Watch live environmental metrics (`Temp`, `Humidity`, `VPD`, `CO2`, `pH`, `EC`) stream every 2 seconds into TimescaleDB.
* **Automated AIOps Self-Healing:** Every 10th cycle, the simulator injects a heat & VPD spike (`27.8°C`). Observe `aiops_engine.py` instantly detect the boundary breach and publish `INCREASE_HVAC_COOLING_AND_AIRFLOW` and `ACTIVATE_ULTRASONIC_HUMIDIFIER` commands back to the PLC.
* **Offline Resilience Failover Test:** Stop the database container mid-run (`docker stop vf_timescaledb`) to simulate a cloud/WAN outage. The engine seamlessly switches to buffering telemetry in `edge_offline_buffer.db` (SQLite) without interrupting farm control.
* **Live Visualization:** Open Grafana at `http://localhost:3000` (Login: `admin` / `admin_password_123`), connect TimescaleDB (`vf_timescaledb:5432`), and visualize live crop microclimate trends.

---

## 🛡️ Governance, Policies & Standards Alignment

* **Zero-Trust OT Isolation Policy (`POL-01`):** Zero direct inbound/outbound internet routing for field PLCs.
* **Bounded AI & Human-in-the-Loop (`POL-02`):** AI control operates strictly within PLC-enforced safety envelopes (`Temp: 18.0–24.5°C`, `VPD: 0.80–1.20 kPa`, `pH: 5.5–6.2`).
* **Compliance Frameworks:** Engineered for **IEC 62443** (Industrial Cybersecurity), **HACCP & GlobalG.A.P.** (Food Safety Traceability), and **NIST AI RMF** (AI Risk Management).

---

## 📄 Included Portfolio Artifacts
* `Vertical_Farming_AIOps_Complete_Portfolio_Deck.pptx` — 10-Slide Executive & Technical Presentation Deck with Speaker Notes.
* `Vertical_Farming_AIOps_Technical_Architecture_Report.pdf` — Full Enterprise System Architecture, DFD, Security & Governance Specification.
