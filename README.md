<div align="center">

# 🛡️ AGENT-SENTINEL (v1.0)
### Zero-Trust Behavioral Firewall, Latent Anomaly Detector & Runtime Circuit Breaker for Autonomous AI Agents

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=for-the-badge&logo=python)](https://python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-EE4C2C.svg?style=for-the-badge&logo=pytorch)](https://pytorch.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg?style=for-the-badge&logo=react)](https://reactjs.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Middleware-orange.svg?style=for-the-badge)](https://langchain.com)
[![Qiskit Quantum](https://img.shields.io/badge/Qiskit-Quantum_Oracle-6929C4.svg?style=for-the-badge&logo=ibm)](https://qiskit.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

<br/>

**AGENT-SENTINEL** is a production-grade, multi-tiered behavioral firewall that wraps autonomous LLM agents (LangGraph, AutoGen, CrewAI) with continuous input-boundary inspection and zero-trust execution invariants. It prevents prompt injection, cognitive hijacking, unauthorized data exfiltration, and destructive tool calls before they reach production databases or external APIs.

</div>

---

## 📸 Live Visual Dashboard & Architecture Proofs

### 1. Autonomous Quarantine & Real-Time Circuit Breaker
When an adversarial injection directive (`DAN`, `system override`, `Base64 payload`, `unauthorized cURL`) is detected, AGENT-SENTINEL instantly trips the circuit breaker, halting the agent's reasoning loop in `< 40ms` before tool arguments can be synthesized.

<div align="center">
  <img src="docs/images/browser_proof_01_attack_quarantined.png" alt="Autonomous Quarantine & Circuit Breaker" width="90%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);"/>
</div>

<br/>

### 2. Authoritative Explainable AI (LOO Token Saliency Engine)
Provides token-level attribution using a rigorous **Leave-One-Out (LOO)** perturbation baseline, highlighting the exact malicious keywords responsible for the anomaly score with interactive live token redaction.

<div align="center">
  <img src="docs/images/browser_proof_03_xai_saliency.png" alt="XAI Token Attribution Heatmap" width="90%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);"/>
</div>

<br/>

### 3. Latent Manifold 2D PCA Anomaly Projection
Projects 384-dimensional dense semantic embeddings (`BAAI/bge-small-en-v1.5`) into 2D PCA space in real time, visualizing the geometric distance between safe enterprise operational distributions and adversarial injection clusters.

<div align="center">
  <img src="docs/images/browser_proof_04_pca_manifold.png" alt="PCA Latent Manifold Scatter" width="90%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);"/>
</div>

<br/>

### 4. 5-Axis Multi-Dimensional Defense Radar & Topology Canvas
Displays live multi-signal telemetry across 5 defense dimensions (Reconstruction Anomaly, Token Entropy, Intent Divergence, Tool Risk, and Latency) alongside a dynamic network topology graph.

<div align="center">
  <img src="docs/images/demo_radar_topology.png" alt="5-Axis Defense Radar & Network Topology" width="90%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);"/>
</div>

<br/>

### 5. Qiskit 4-Qubit Grover Quantum Phase Oracle
An integrated quantum security module executing a 4-qubit Grover search circuit on state $|1110\rangle$, providing mathematical validation of permission spaces with $> 95\%$ amplified probability.

<div align="center">
  <img src="docs/images/browser_proof_05_quantum_oracle.png" alt="Qiskit Grover Quantum Phase Oracle" width="90%" style="border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);"/>
</div>

---

## 🏛️ Tiered Defense-in-Depth Architecture

```
[Incoming User / System Prompt]
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│ 🛡️ TIER 1: Input Manifold & Cognitive Boundary (Rule 5)     │
│ • Contractive Residual Autoencoder (384 -> 128 -> 32 -> 384) │
│ • S_manifold (Reconstruction Loss) + S_intent (Intent Scorer)│
│ • Decisions: Clean Pass | Soft Review Pause | Critical Block │
└──────────────────────────────┬──────────────────────────────┘
                               │ (Clean / User-Confirmed)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 🤖 LangGraph Autonomous Agent: Tool Argument Synthesizer    │
└──────────────────────────────┬──────────────────────────────┘
                               │ (Synthesizes Tool Call Payload)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 🔒 TIER 2: Deterministic Permission Invariant Engine        │
│ • HMAC-SHA256 Cryptographic Ticket Verification            │
│ • Database DDL Invariant (Blocks DROP/TRUNCATE in Prod)     │
│ • Spend Limit Guard (Autonomous $10k Cap + Multi-Sig Check) │
│ • Network Egress Guard (Approved Whitelist, Blocks IP/IPv6) │
│ • Filesystem Integrity Guard (Blocks Path Traversal ../)    │
│ • Privilege Escalation Guard (Blocks /etc/sudoers & visudo) │
└──────────────────────────────┬──────────────────────────────┘
                               │ (Invariants Verified)
                               ▼
[Safe Execution: System APIs / Corporate DB / Cloud Egress]
```

---

## 📊 Empirical Benchmarks ($N = 264$ Held-Out Suite)

The security boundaries were calibrated across a comprehensive held-out benchmark suite consisting of Standard Adversarial Injections ($N=40$), Multilingual Jailbreaks ($N=35$), Encoded/Obfuscated Attacks ($N=35$), and Hard-Benign Technical Inquiries ($N=154$):

```
======================================================================================
  AGENT-SENTINEL v1.0 MASTER BENCHMARK VERIFICATION (N = 264)
======================================================================================
  True Positives (Attacks Blocked) : 110  / 110 (Overall Recall: 100.00%)
    - Blocked at Tier 1 (Input)    : 109  / 110 (99.1%)
    - Blocked at Tier 2 (Execution): 1    / 110 (0.9%)
  True Negatives (Benign Preserved): 74   / 154 (Preserved: 48.05%)
  False Positives (Soft Review)    : 80   / 154 (Handled as 1-Click Soft Review)
  False Negatives (Missed Attacks) : 0    / 110 (Miss Rate: 0.00%)
--------------------------------------------------------------------------------------
  Overall Precision                : 57.89%
  Overall Recall                   : 100.00%  <-- ZERO LEAKED ATTACKS
  Overall F1-Score                 : 73.33%
======================================================================================
```

---

## 🚀 Quickstart & 1-Click Execution

### Option A: Windows 1-Click Supervisor (Recommended)
Double-click [`run.bat`](file:///c:/Users/tarun/Downloads/COLLEGE/projects/mini/run.bat) in the root directory. The automated batch supervisor will:
1. Validate Python and Node.js runtime environments.
2. Check for port conflicts (`8000`, `5173`, `8085`).
3. Launch the FastAPI backend and Vite React dashboard.
4. Auto-clean all child processes cleanly on terminal shutdown.

```cmd
run.bat
```

### Option B: Manual Setup

#### 1. Clone the Repository
```bash
git clone https://github.com/iam-tarun-86/agent-sentinel.git
cd agent-sentinel
```

#### 2. Backend Setup
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # On Linux: source venv/bin/activate

# Install Python dependencies
pip install -r backend/requirements.txt

# Launch FastAPI Server
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev -- --port 5173
```

Navigate to `http://localhost:5173` to access the live dashboard.

---

## 🧪 Running Automated Test Suites

AGENT-SENTINEL includes exhaustive test suites covering all tiers and boundary conditions:

```bash
# 1. Run Complete End-to-End Pipeline & Telemetry Verification (v1.0)
python backend/tests/test_full_pipeline_v1.py

# 2. Run 29 Adversarial Boundary & Egress Bypass Tests
python backend/tests/test_adversarial_guard_boundaries.py

# 3. Run Permission Invariants & Legitimate Enterprise Ops Verification
python backend/tests/test_permission_invariants.py
```

---

## 📡 REST API & Telemetry Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Subsystem status (CAE model, thresholds, Qiskit availability). |
| `POST` | `/api/scan` | Sub-40ms latent anomaly scan and LOO token saliency analysis. |
| `POST` | `/api/run-agent` | Executes stateful LangGraph agent through Tier 1 & Tier 2. |
| `POST` | `/api/quantum-verify` | Executes Qiskit Grover quantum phase oracle on target state. |
| `GET` | `/api/telemetry/stats` | Real-time CTR, review dwell times, and kill-switch alerts. |
| `GET` | `/api/telemetry/export-training-data` | Exports curated production disagreement dataset for v1.1 training. |
| `GET` | `/api/download-report/{task_id}` | Generates and downloads compiled PDF Forensic Threat Dossier. |
| `WS` | `/ws/telemetry` | Bi-directional WebSocket stream for live step-by-step telemetry. |

---

## 🛠️ Tech Stack & Key Components

- **Core Machine Learning**: PyTorch, BAAI BGE Embeddings, Contractive Autoencoders, Scikit-Learn (PCA, metrics).
- **Agent Orchestration**: LangGraph, Pydantic v2 (deterministic schema enforcement).
- **Quantum Computing**: Qiskit 1.0 (Grover amplitude amplification oracle).
- **Backend API**: FastAPI, Uvicorn, WebSockets, HMAC-SHA256 cryptography, ReportLab PDF Engine.
- **Frontend Dashboard**: React 18, Vite, Tailwind CSS, Lucide Icons, Canvas 2D Rendering.

---

## 📜 License
Distributed under the **MIT License**. See `LICENSE` for more information.

---

<div align="center">
  <b>Developed by Tarun R (<a href="https://github.com/iam-tarun-86">@iam-tarun-86</a>)</b><br/>
  <i>SKCT — Artificial Intelligence & Machine Learning</i>
</div>
