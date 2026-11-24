# PhishGuard AI: Multi-Agent Personalized Phishing Detection & Explainable Threat Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%2019%20%2B%20Vite-61DAFB.svg)](https://react.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Styling-Tailwind%20CSS-38B2AC.svg)](https://tailwindcss.com/)
[![Machine Learning](https://img.shields.io/badge/ML-XGBoost%20%7C%20RandomForest%20%7C%20TF--IDF-FF6F00.svg)](https://scikit-learn.org/)
[![Database](https://img.shields.io/badge/Dual%20DB-SQLite%20%2B%20MongoDB-47A248.svg)](https://www.mongodb.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **PhishGuard AI** is an advanced cybersecurity platform that unifies **specialized machine learning classifiers**, **live external threat intelligence** (Google Safe Browsing v4 & VirusTotal v3), **dual-memory Retrieval-Augmented Generation (RAG)**, and an **Explainable Bayesian Risk Engine** to detect, deconstruct, and personalize defense against spear-phishing, credential harvesting, scam SMS, and social engineering attacks in real time.

---

## 📑 Table of Contents

- [Overview & Key Innovations](#-overview--key-innovations)
- [System Architecture Snapshot](#-system-architecture-snapshot)
- [Multi-Agent Threat Detection Pipeline](#-multi-agent-threat-detection-pipeline)
- [Dual-Memory RAG Architecture](#-dual-memory-rag-architecture)
- [External Threat Intelligence Engine](#-external-threat-intelligence-engine)
- [Repository Structure](#-repository-structure)
- [Installation & Quick Start](#-installation--quick-start)
- [Configuration (.env)](#-configuration-env)
- [API Documentation Summary](#-api-documentation-summary)
- [Complete Documentation Suite](#-complete-documentation-suite)
- [Citation & Research Paper Foundation](#-citation--research-paper-foundation)

---

## 🌟 Overview & Key Innovations

Traditional phishing filters rely on static blocklists or single generic NLP models that suffer from high false-positive rates, blind spots against zero-day URLs, and zero contextual relevance to the end user. **PhishGuard AI** overcomes these challenges through:

1. **Tri-Agent ML Ensemble**:
   - **Text Agent**: TF-IDF Vectorizer + Calibrated Logistic Regression scoring lexical triggers, urgent calls to action, payment patterns, and credential-harvesting phrasing.
   - **URL Agent**: Extreme Gradient Boosting (XGBoost) trained on 14 high-signal structural and lexical features from the 235K-sample **PhiUSIIL** phishing dataset.
   - **Sender Agent**: Random Forest Classifier evaluating RFC-compliant email headers, display name spoofing, domain age heuristics, and lookalike impersonation.
2. **Deterministic Bayesian Evidence Fusion**:
   - Scores threats on a calibrated 0–100 scale using dynamic channel-weighted Bayesian inference.
   - Strict guardrails: **Zero external threat detections never unilaterally marks a threat safe** when internal ML flags high risk.
3. **Live Dual Threat Intelligence Corroboration**:
   - Parallel non-blocking lookups against **Google Safe Browsing API v4** and **VirusTotal API v3**.
   - 24-hour TTL caching in **MongoDB** (`url_threat_checks` collection) indexed by SHA-256 URL hashes.
4. **Decoupled Dual-Memory RAG**:
   - **Incident RAG**: Vector store of verified phishing campaigns and tactics using cosine similarity (similarity threshold $\ge 0.55$) and tactical delta detection (*"What Changed?"*).
   - **User Profile RAG**: Dynamic conversational semantic memory storing individual user roles, technical proficiency, subscribed cloud services, and threat exposures.
5. **Explainable AI (XAI) & Dynamic Defense Action Plans**:
   - SHAP-style agent delta attribution graphs and multi-dimensional signal coverage matrices.
   - Generative AI explanations calibrated to the user's preferred comprehension tier (*Simple*, *Balanced*, or *Technical*) with step-by-step interactive defense checklists.

---

## 🏗️ System Architecture Snapshot

```
                       [ RAW THREAT INPUT ]
             (Email Body, SMS, URL, Sender Headers)
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 1: Ingestion & Preprocessing    │
            │ (Markdown Normalization, Entity Extr.)│
            └──────────────────┬────────────────────┘
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 2: AI Multi-Agent Orchestrator  │
            └──────┬───────────┼───────────┬────────┘
                   │           │           │
         ┌─────────▼──┐  ┌─────▼─────┐  ┌──▼──────────┐
         │ Text Agent │  │ URL Agent │  │Sender Agent │
         │  TF-IDF+LR │  │  XGBoost  │  │Random Forest│
         └─────────┬──┘  └─────┬─────┘  └──┬──────────┘
                   │           │           │
                   │     ┌─────▼───────────▼─────────┐
                   │     │ External URL Intel Engine │
                   │     │ Google Safe Browsing v4   │
                   │     │ VirusTotal API v3         │
                   │     │ MongoDB Cache (24h TTL)   │
                   │     └─────────────┬─────────────┘
                   │                   │
                   ▼                   ▼
            ┌───────────────────────────────────────┐
            │ Stage 5: Incident Memory RAG          │
            │ (ChromaDB Vector Campaign Similarity) │
            └──────────────────┬────────────────────┘
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 6: Bayesian Risk Engine         │
            │ (Evidence Weighting & Calibrated Score│
            └──────────────────┬────────────────────┘
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 7: Explainable AI (XAI)         │
            │ (SHAP Deltas & Multi-Factor Coverage) │
            └──────────────────┬────────────────────┘
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 8: User Profile Semantic RAG    │
            │ (Role, Services, Habits, Awareness)   │
            └──────────────────┬────────────────────┘
                               │
                               ▼
            ┌───────────────────────────────────────┐
            │ Stage 9-11: Multi-Provider GenAI Layer│
            │ Evidence Grounded | Personalized Plan │
            └──────────────────┬────────────────────┘
                               │
                               ▼
                 [ 16-SECTION SECURITY REPORT ]
```

---

## 🤖 Multi-Agent Threat Detection Pipeline

| Agent | Core Algorithm / Framework | Training Dataset / Basis | Target Attributes & Signals |
| :--- | :--- | :--- | :--- |
| **Text Agent** | TF-IDF (10,000 max features, n-grams 1–2) + Logistic Regression | CEAS_08, Enron, Nazario, SMS Spam Corpus | Urgency markers, coercive language, financial demands, credential harvesting verbs |
| **URL Agent** | XGBoost (14 engineered PhiUSIIL signals) + Heuristic Parser | PhiUSIIL URL Dataset (235,795 rows) | URL length, IP host, subdomain depth, high-abuse TLD, entropy, obfuscation, token matching |
| **Sender Agent**| Random Forest Classifier (100 estimators) | Enron Corpus Header Metadata (447K emails) | Display name mismatch, lookalike domain, free email provider spoofing, SPF/DKIM flags |
| **External Intel**| Google Safe Browsing API v4 & VirusTotal API v3 | Live Threat Feeds / Vendor Consensus | Threat lists, malicious engine detection ratio, scan status |
| **Incident RAG**| Vector Similarity Matching (Cosine distance) | Historical Incident Database | Tactical evolution matching, campaign lineage, delta detection |
| **Risk AI** | Bayesian Dynamic Weight Evidence Synthesis | Calibrated Fusion Math | Composite risk score (0–100), categorical severity (Low/Medium/High), confidence |

---

## 🧠 Dual-Memory RAG Architecture

PhishGuard AI introduces a strict architectural decoupling between **Threat Memory** and **Identity Memory**:

1. **Incident Memory RAG (`rag_service.py`)**:
   - Embeds confirmed malicious attacks and historical reports into vector space.
   - Enforces a strict similarity threshold ($\ge 0.55$). If no past match exists, it reports *"No sufficiently similar previous incident found"*.
   - When similarity reaches $\ge 0.70$, it generates a **"What Changed?" Tactical Campaign Evolution** comparison to identify evasion adaptations.
2. **User Profile Memory RAG (`user_profile_rag.py`)**:
   - Indexes user identity, job role, software ecosystems, online banking habits, and security awareness.
   - Provides personalized threat exposure context during analysis without artificially altering the objective Bayesian risk score.

---

## 🌐 External Threat Intelligence Engine

- **Normalization**: Hostname lowercasing, scheme enforcement, default port stripping, query parameter sorting, fragment removal, and SHA-256 fingerprint generation.
- **MongoDB Caching Layer**: Checks `url_threat_checks` collection with a 24-hour TTL before consuming external provider quotas.
- **Concurrent Dispatch**: Parallel non-blocking execution of Google Safe Browsing and VirusTotal lookups using Python `ThreadPoolExecutor`.
- **Defensive Wording**: Adheres to strict cybersecurity reporting rules:
  - *"Not identified as a known Google Safe Browsing threat"* (never *"This URL is safe"*).
  - *"No malicious detections reported by queried engines"* for 0-hit VirusTotal scans.
  - Clear labeling for offline/demo simulations: `Demo Mode — Simulated`.

---

## 📂 Repository Structure

```
PhishGuard AI/
├── Backend/
│   ├── app/
│   │   ├── models/            # SQLAlchemy models (User, Profile, Submission, Assessment, Meta)
│   │   ├── routes/            # FastAPI API routers (auth, analyze, profile, incidents, analytics)
│   │   ├── services/          # Core agents, threat intel, RAG, Bayesian engine, GenAI gateway
│   │   ├── database.py        # SQLite relational engine & session factory
│   │   ├── database_mongo.py  # MongoDB client & collection cache manager
│   │   ├── config.py          # Pydantic BaseSettings environment manager
│   │   └── main.py            # FastAPI application entrypoint & middleware setup
│   ├── saved_models/          # Pickled ML artifacts (url_agent_xgboost.pkl, etc.)
│   ├── test_analyze_threat_workflow.py # E2E analyze threat integration tests
│   ├── test_genai_output_layer.py      # GenAI output audit & test suite
│   ├── test_url_threat_intel_full.py   # External threat intel test suite
│   └── requirements.txt       # Python backend dependencies
├── Frontend/
│   ├── src/
│   │   ├── pages/             # React 19 pages (LandingPage, SubmitAnalysisPage, etc.)
│   │   ├── components/        # UI components (RiskGauge, AgentDeltaCard, WhatChanged, etc.)
│   │   ├── api/               # Axios API client wrapper with JWT interceptors
│   │   └── App.jsx            # React root router & auth protection
│   ├── package.json           # Frontend dependencies & scripts
│   └── vite.config.js         # Vite configuration
├── dataset/
│   ├── PhiUSIIL_Phishing_URL_Dataset.csv # 235,795 URLs (55 features)
│   ├── enron_data_fraud_labeled_.csv    # 447,417 corporate emails
│   ├── spam_sms.csv                     # 5,572 mobile SMS messages
│   ├── Email content/                   # CEAS_08, Nazario, Ling, Nigerian Fraud, SpamAssassin
│   └── DATASET_INFO.md                  # Comprehensive dataset specification (853K+ records)
├── docs/                      # Complete Architecture, PRD, TRD & Research Foundation
│   ├── PRD.md
│   ├── TRD.md
│   ├── DATABASE_SCHEMA.md
│   ├── ARCHITECTURE_AND_FLOW.md
│   ├── BACKEND_SPECIFICATION.md
│   ├── SCREEN_OVERVIEW.md
│   └── RESEARCH_PAPER_FOUNDATION.md
└── README.md                  # Main Repository Guide (This file)
```

---

## 🚀 Installation & Quick Start

### Prerequisites
- **Python 3.10+** (with `pip` and `virtualenv`)
- **Node.js 18+** & `npm`
- **MongoDB** (Local instance on `mongodb://localhost:27017` or MongoDB Atlas URI)

### 1. Backend Setup

```bash
# Navigate to the backend directory
cd Backend

# Create and activate Python virtual environment
python -m venv venv
# On Windows (PowerShell):
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env
# (Configure your API keys if needed; works offline / in demo mode out of the box)

# Start the FastAPI server (runs database seeding automatically on startup)
python run.py
# Or on Windows with the Python launcher:
py -3.13 run.py
# Or directly via Uvicorn:
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
The backend API and Swagger UI documentation will be live at:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`
- **Health Check**: `http://127.0.0.1:8000/api/health`

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd ../Frontend

# Install NPM dependencies
npm install

# Start Vite dev server
npm run dev
```
The application will launch at `http://localhost:5173`.

---

## ⚙️ Configuration (.env)

The backend configuration is managed via [Backend/.env](file:///d:/WebSites/PhishGuard%20AI/Backend/.env) (refer to [Backend/.env.example](file:///d:/WebSites/PhishGuard%20AI/Backend/.env.example)):

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `SECRET_KEY` | Secret key for signing JWT tokens | `phishguard_ai_secure_development_secret_key...` |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token lifespan in minutes | `10080` (7 days) |
| `MONGODB_URI` | MongoDB connection URI | `mongodb://127.0.0.1:27017` |
| `MONGODB_DB_NAME` | MongoDB database name | `phishguard_ai` |
| `DATABASE_URL` | Relational SQLite database connection string | `sqlite:///./phishguard.db` |
| `GOOGLE_SAFE_BROWSING_API_KEY` | Google Safe Browsing API v4 key | Optional (Simulated demo mode enabled if omitted) |
| `VIRUSTOTAL_API_KEY` | VirusTotal API v3 key | Optional (Simulated demo mode enabled if omitted) |
| `DEMO_INTEL_MODE` | Toggle simulated intelligence fallback | `true` |
| `GEMINI_API_KEY` / `OPENAI_API_KEY` | LLM inference API credentials | Optional (Deterministic offline fallback if omitted) |

---

## 🔌 API Documentation Summary

| Method | Endpoint | Description | Protected |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/auth/register` | Register a new user account | No |
| `POST` | `/api/auth/login` | Authenticate user & issue JWT bearer token | No |
| `POST` | `/api/analyze` | Submit threat input for 11-stage multi-agent analysis | **Yes** |
| `POST` | `/api/threat-intel/check` | Standalone external URL threat intelligence lookup | **Yes** |
| `GET` | `/api/threat-intel/status`| External threat intel API health and cache stats | **Yes** |
| `GET` | `/api/profile/me` | Fetch authenticated user profile & security tier | **Yes** |
| `POST` | `/api/profile/assistant` | Natural language conversational profile assistant | **Yes** |
| `POST` | `/api/profile/assistant/confirm` | Confirm & persist profile changes with diff preview | **Yes** |
| `GET` | `/api/profile/completeness` | Dimension-based completeness breakdown (8 pillars) | **Yes** |
| `GET` | `/api/incidents/history` | User past incident submission history & RAG links | **Yes** |
| `POST` | `/api/feedback` | Ground-truth user feedback loop on analysis results | **Yes** |
| `GET` | `/api/analytics/summary` | Global and personal telemetry security metrics | **Yes** |

---

## 📚 Complete Documentation Suite

For exhaustive technical, architectural, and design details, consult the dedicated documentation files in the `docs/` folder:

- 📋 [**Product Requirements Document (PRD)**](file:///d:/WebSites/PhishGuard%20AI/docs/PRD.md): Product vision, user personas, functional specifications, and release phases.
- ⚙️ [**Technical Requirements Document (TRD)**](file:///d:/WebSites/PhishGuard%20AI/docs/TRD.md): Engineering specs, ML model parameters, non-functional requirements, security controls, and SLAs.
- 💾 [**Database Architecture & Schema (DATABASE_SCHEMA.md)**](file:///d:/WebSites/PhishGuard%20AI/docs/DATABASE_SCHEMA.md): Complete ERD diagrams, SQLite schema, MongoDB collections, and ChromaDB vector namespaces.
- 📐 [**Architecture & Pipeline Flow (ARCHITECTURE_AND_FLOW.md)**](file:///d:/WebSites/PhishGuard%20AI/docs/ARCHITECTURE_AND_FLOW.md): End-to-end 11-stage autonomous execution trace and detailed Mermaid sequence diagrams.
- 🔧 [**Backend Specification (BACKEND_SPECIFICATION.md)**](file:///d:/WebSites/PhishGuard%20AI/docs/BACKEND_SPECIFICATION.md): Deep-dive into all FastAPI routes, agent logic, Bayesian mathematics, and LLM gateway fallbacks.
- 🖥️ [**Screen & UI Component Overview (SCREEN_OVERVIEW.md)**](file:///d:/WebSites/PhishGuard%20AI/docs/SCREEN_OVERVIEW.md): Page-by-page breakdown of all 12 frontend views and 21 visual components.
- 🎓 [**Research Paper Foundation (RESEARCH_PAPER_FOUNDATION.md)**](file:///d:/WebSites/PhishGuard%20AI/docs/RESEARCH_PAPER_FOUNDATION.md): Academic research blueprint, formal problem definition, empirical benchmark results across 853K+ samples, ablation studies, and IEEE citations.

---

## 🔬 Citation & Research Paper Foundation

If you use PhishGuard AI or its components in academic research or engineering publications, please cite the framework:

```bibtex
@article{phishguard_ai_2026,
  title={PhishGuard AI: Explainable Multi-Agent Threat Intelligence with Dual-Memory Retrieval-Augmented Generation for Personalized Phishing Defense},
  author={Puppalwar, Nikhil and Contributors},
  journal={Generative AI Capstone Technical Reports},
  year={2026},
  url={https://github.com/nikhilpuppalwar/PHISHGUARD-AI}
}
```

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
