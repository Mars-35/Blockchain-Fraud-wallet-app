# 🛡️ FraudGuard — AI-Powered Blockchain Wallet Fraud Detection

FraudGuard is a full-stack **ML + Explainable AI (SHAP) + GenAI RAG** platform for scanning Ethereum and Bitcoin wallets in real time, scoring behavioral risk with a calibrated gradient-boosted ensemble, and generating cited, privacy-preserving analyst reports.

> 📖 **Full Technical Deep Dive:** See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for architecture diagrams, exact math for all 9 engineered features, ML/SHAP/RAG pipelines, honest audit notes, and interview Q&A.

---

## Screenshots

### Landing Page
![FraudGuard Landing Page](docs/screenshots/01-landing.png)

### Sign In / Create Account
![FraudGuard Login Page](docs/screenshots/02-login.png)

### Analyst Dashboard (Scan, Risk Gauge, Stats & History)
![FraudGuard Dashboard](docs/screenshots/03-dashboard.png)

### Explainable AI (SHAP Feature Attributions)
![FraudGuard SHAP Analysis](docs/screenshots/04-shap-xai.png)

### Live AI Risk Report (SHAP + ChromaDB RAG + Cited Sources)
![FraudGuard AI Risk Report](docs/screenshots/05-ai-report.png)

---

## Key Features

- **Live On-Chain Fetching**: Async transaction collection from **Etherscan V2** (Ethereum) and **BlockCypher** (Bitcoin) via `httpx`.
- **9 Behavioral Features**: Transaction count, avg/max/std value, frequency, active time span, large-transfer ratio, 1-hour sliding-window burst activity, and in/out ratio.
- **Calibrated ML Ensemble**: **XGBoost** + **LightGBM**, each wrapped in `CalibratedClassifierCV(cv=3, method="isotonic")`, averaged into a `0–1` risk score (`<0.3` Low Risk, `0.3–0.7` Medium Risk, `>0.7` High Risk).
- **SHAP Explainability**: `shap.TreeExplainer` computes per-feature positive/negative contributions saved as JSON with every scan.
- **Privacy-Preserving RAG Risk Report** (`POST /scan/{scan_id}/explain`): Queries **ChromaDB** fraud-pattern playbooks using positive SHAP factors and sends **only anonymized numeric metrics** (never wallet address or user details) to a **LangChain `ChatOpenAI`** model to write a cited `<200`-word analyst brief.
- **Batch CSV Screening**: Upload CSV files via `/scan-batch`.
- **JWT Auth & Isolation**: Salted `bcrypt` passwords, `HS256` JWT tokens, and strict per-user scan ownership.
- **Dual Database Ready**: Defaults to zero-setup local **SQLite** (`fraud_wallet_v2.db`), or set `DATABASE_URL` in `backend/.env` for cloud **PostgreSQL** (Neon / Supabase / RDS).

---

## Quick Start (One Command)

### Mac / Linux
```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && ([ -f .env ] || cp .env.example .env) && python main.py
```

### Windows (PowerShell)
```powershell
cd backend; py -3.11 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; if (!(Test-Path .env)) { Copy-Item .env.example .env }; python main.py
```

Then open:
- **App UI**: `http://127.0.0.1:8001`
- **API Docs**: `http://127.0.0.1:8001/docs`

---

## Environment Variables (`backend/.env`)

Copy `backend/.env.example` to `backend/.env` and configure:

- `DATABASE_URL` — Leave default (`sqlite:///./fraud_wallet_v2.db`) for zero-setup local use, or paste a PostgreSQL URL (Neon / Supabase / RDS).
- `ETHERSCAN_API_KEY` — Required for live Ethereum wallet scans.
- `BLOCKCYPHER_API_TOKEN` — Optional for Bitcoin scans (higher rate limits).
- `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL` — Required for `/scan/{scan_id}/explain` AI Risk Reports (supports Groq, OpenAI, Gemini OpenAI-compat, OpenRouter, or Ollama).
- `SECRET_KEY` — Long random string for JWT signing.

See [GENAI_SETUP.md](GENAI_SETUP.md) for LLM setup tips.

---

## API Overview

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/auth/register`, `/auth/login`, `GET /auth/me` | Account signup, JWT login, profile |
| `POST` | `/scan-wallet` | Fetch live txs, engineer 9 features, score + SHAP, save scan |
| `POST` | `/scan-batch` | Batch CSV wallet screening |
| `GET` | `/scan-history` | Authenticated user's saved scans |
| `POST` | `/flag-scan/{scan_id}` | Submit analyst feedback (`1` fraud / `0` false positive) |
| `POST` | `/scan/{scan_id}/explain` | Generate cited RAG + LangChain analyst report |
| `POST` | `/retrain` | Retrain and hot-reload calibrated models |

---

## Project Layout

```text
├── backend/
│   ├── main.py                 # FastAPI entrypoint (port 8001, no-cache middleware)
│   ├── config.py               # .env settings + PostgreSQL URL normalization
│   ├── database.py             # SQLAlchemy ORM (WalletScan, pool_pre_ping)
│   ├── models_user.py          # User ORM model
│   ├── auth.py / security.py   # JWT HS256 + bcrypt authentication
│   ├── data_collection.py      # Async Etherscan V2 & BlockCypher clients
│   ├── feature_engineering.py  # 9 normalized behavioral features
│   ├── train_model.py          # Calibrated XGBoost + LightGBM training
│   ├── model_loader.py         # Ensemble inference + TreeSHAP explainer
│   ├── rag.py                  # Ephemeral ChromaDB over knowledge/*.md
│   ├── explain.py              # Privacy-preserving LangChain RAG report
│   ├── migrate_db.py           # Idempotent SQLite/PostgreSQL schema sync
│   ├── knowledge/              # Curated fraud-pattern markdown notes
│   ├── models/                 # Trained .pkl model artifacts
│   └── .env.example            # Safe environment template
├── frontend/                   # HTML / CSS / Vanilla JS UI
└── docs/
    ├── ARCHITECTURE.md         # Complete technical & GenAI architecture guide
    └── screenshots/            # Live sample output screenshots
```
