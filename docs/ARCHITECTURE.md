# FraudGuard (`fraud-wallet-app`) — Complete Engineering, ML & GenAI Technical Architecture Document

> **Repository:** [Mars-35/Blockchain-Fraud-wallet-app](https://github.com/Mars-35/Blockchain-Fraud-wallet-app) · **Dedicated Port:** `http://127.0.0.1:8001` · **Stack:** Python 3.11, FastAPI, SQLAlchemy (Neon PostgreSQL 18.7 / SQLite fallback), XGBoost, LightGBM, scikit-learn Isotonic Calibration, SHAP, ChromaDB, LangChain (`ChatOpenAI`), HTML5/CSS3/Vanilla JS

---

## 1. Executive Summary

**FraudGuard** is an end-to-end **ML + Explainable AI (XAI) + GenAI RAG** blockchain security platform that scores Ethereum and Bitcoin wallet addresses for suspicious behavioral patterns in real time.

It combines **four complementary layers** instead of relying blindly on a black-box score or a pure LLM:
1. **Live On-Chain Data Collection:** Async fetches up to `200` recent transactions from **Etherscan V2** (Ethereum) or **BlockCypher** (Bitcoin).
2. **Domain Feature Engineering:** Converts raw transaction histories into **9 normalized behavioral features** (value variance, frequency, active span, burst sliding window, large-transfer ratio, in/out flow ratio).
3. **Calibrated Gradient-Boosted Ensemble + SHAP:** Runs **XGBoost** and **LightGBM** wrapped in **Isotonic Calibration**, averages their probabilities into a `0–1` risk score, and explains *each feature's push direction* using **`shap.TreeExplainer`**.
4. **Privacy-Preserving RAG Analyst Report:** Retrieves relevant fraud-pattern playbooks from **ChromaDB**, feeds **anonymized scan stats + top SHAP factors** (never the wallet address or user identity!) into a LangChain LLM, and returns a cited `<200`-word analyst brief.

### System Architecture

```mermaid
flowchart LR
    U["Browser User\n(:8001)"] --> FE["HTML / CSS / JS\n(frontend/)"]
    FE -->|"REST JSON + Bearer JWT"| API["FastAPI Backend\n(backend/main.py :8001)"]

    API --> AUTH["JWT + bcrypt Auth\n(auth.py / security.py)"]
    API --> DC["Async Blockchain Client\n(data_collection.py)"]
    DC --> ETH["Etherscan V2 API\n(Ethereum)"]
    DC --> BTC["BlockCypher API\n(Bitcoin)"]

    DC --> FEAT["9-Feature Engine\n(feature_engineering.py)"]
    FEAT --> ENS["Calibrated Ensemble\nXGBoost + LightGBM\n(model_loader.py)"]
    ENS --> SHAP["SHAP TreeExplainer\n(mean attribution)"]

    SHAP --> PG[("Neon PostgreSQL 18.7\n(SQLite fallback)")]
    API --> EXP["Explain Router\n(explain.py)"]
    EXP --> PG
    EXP --> CH[("ChromaDB Ephemeral\n4 Fraud-Pattern Notes")]
    EXP --> LLM["LangChain ChatOpenAI\n(temperature=0.2)"]
```

---

## 2. Live Sample Output Screenshots

> Captured directly from the running app at `http://127.0.0.1:8001` connected to live Neon PostgreSQL, calibrated XGBoost/LightGBM, TreeSHAP, Ephemeral ChromaDB, and LangChain LLM.

### Landing Page
![FraudGuard Landing Page](screenshots/01-landing.png)

### Sign In / Registration
![FraudGuard Login Page](screenshots/02-login.png)

### Analyst Dashboard (Scan, Risk Gauge, Stats & History)
![FraudGuard Dashboard](screenshots/03-dashboard.png)

### Live AI Risk Report (SHAP + ChromaDB RAG + Cited Sources)
![FraudGuard AI Risk Report](screenshots/05-ai-report.png)

---

## 3. Languages, Frameworks & Libraries — What and Why

### 3.1 Programming Languages

| Language | Where Used | Why Chosen |
| :--- | :--- | :--- |
| **Python 3.11** | FastAPI API, async HTTP collection, feature engineering, XGBoost/LightGBM, SHAP, ChromaDB, LangChain, training scripts | Standard ecosystem for tabular ML, XAI (`shap`), and GenAI (`langchain-openai`, `chromadb`). Python 3.11 has strong binary wheel support (`xgboost`, `lightgbm`, `tokenizers<1.0`). |
| **HTML5** | `frontend/index.html`, `login.html`, `dashboard.html` | Simple multi-page flow (landing → login → dashboard) with zero bundler setup. |
| **CSS3** | `frontend/styles.css` | Clean custom dark security dashboard styling with zero framework bloat. |
| **Vanilla JavaScript (ES Modules)** | `frontend/app.js`, `auth.js`, `report.js` | Authenticated `authFetch()` wrapper, dynamic scan history table, `MutationObserver` syncing the AI report dropdown automatically whenever scans update. |
| **SQL** | PostgreSQL / SQLite via SQLAlchemy 2.0 (`database.py`, `migrate_db.py`) | ACID storage for `users` and `wallet_scans` with foreign-key user isolation. |
| **Markdown** | `backend/knowledge/*.md` | Human-editable, version-controlled fraud-pattern knowledge base indexed directly into ChromaDB. |

### 3.2 Core Libraries (`backend/requirements.txt`)

| Category | Library | Role in FraudGuard | Why This Over Alternatives |
| :--- | :--- | :--- | :--- |
| **API Server** | `fastapi==0.115.0`, `uvicorn[standard]==0.30.6` | Async REST API, Pydantic validation, OpenAPI `/docs`, static file serving | Native `async`/`await` pairs directly with `httpx.AsyncClient` for non-blocking blockchain API calls. |
| **HTTP Client** | `httpx==0.27.2` | Async Etherscan V2 & BlockCypher requests (`15 s` timeout) | Modern async replacement for blocking `requests`, keeps FastAPI event loop responsive during slow chain calls. |
| **ORM & Database** | `SQLAlchemy==2.0.36`, `psycopg2-binary==2.9.10` | Unified ORM across Neon PostgreSQL & SQLite (`pool_pre_ping=True`, `pool_recycle=300`) | Same codebase runs locally on SQLite or in the cloud on Neon PostgreSQL just by changing `DATABASE_URL`. |
| **Auth & Security** | `python-jose[cryptography]`, `passlib[bcrypt]`, `email-validator` | HS256 JWT (`60 min` default TTL) + salted bcrypt hashing + email validation | Stateless bearer auth with per-user DB isolation (`WalletScan.user_id == current_user.id`). |
| **ML Ensemble** | `xgboost==2.0.3`, `lightgbm==4.2.0`, `scikit-learn==1.5.2`, `joblib==1.4.2`, `numpy==2.1.3` | Dual gradient-boosted trees + `CalibratedClassifierCV(cv=3, method="isotonic")` | Tree ensembles dominate structured tabular behavioral data, train in seconds, handle non-linear thresholds, and run fast on CPU — far more practical than deep neural nets on 9 tabular features. |
| **Explainability (XAI)** | `shap>=0.40.0` | `shap.TreeExplainer` exact game-theoretic feature attributions per prediction | Converts an opaque probability into exact signed feature contributions (*why* this specific wallet scored high or low). |
| **Vector Retrieval** | `chromadb`, `tokenizers<1.0` | `EphemeralClient` cosine search over 4 curated fraud-pattern markdown notes | Zero disk state or external embedding key required. `tokenizers<1.0` pinned because `tokenizers 1.0` removed `enable_truncation`, breaking ChromaDB's ONNX path (`502` fix). |
| **GenAI Report** | `langchain-openai` | Provider-agnostic `ChatOpenAI` (`LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`) | Works seamlessly with Groq, OpenAI, Gemini OpenAI-compat, OpenRouter, or local Ollama without changing code. |
| **Batch Uploads** | `python-multipart` + stdlib `csv` / `io` | Multipart CSV upload parsing for `/scan-batch` | Handles bulk wallet screening without adding heavy CSV parsing dependencies. |

---

## 4. Data Storage Architecture

### 4.1 Dual Storage Design

| Layer | Technology | Location | Current Verified State |
| :--- | :--- | :--- | :--- |
| **Relational Database** | **Neon PostgreSQL 18.7** (cloud; SQLite fallback at `fraud_wallet_v2.db`) | `DATABASE_URL` in `backend/.env` | `users: 14`, `wallet_scans: 41` (sequences synced) |
| **Vector Knowledge Base** | **ChromaDB `EphemeralClient`** (in-memory) | Rebuilt on first `/explain` call from `backend/knowledge/*.md` | `4` fraud-pattern docs (`brust.md`, `collection.md`, `large.md`, `passthrough.md`) |
| **Trained ML Artifacts** | `joblib` / `pickle` `.pkl` files | `backend/models/` | `xgboost_model.pkl`, `lightgbm_model.pkl` (calibrated ensembles) |

### 4.2 Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ WALLET_SCANS : owns

    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        datetime created_at
    }
    WALLET_SCANS {
        int scan_id PK
        int user_id FK
        string wallet_address
        string blockchain
        int transaction_count
        float avg_value
        float max_value
        float std_value
        float transaction_frequency
        float burst_activity
        float xgboost_score
        float lightgbm_score
        float fraud_probability
        string risk_level
        text shap_data
        int user_feedback
        datetime timestamp
    }
```

### 4.3 Why `shap_data` Is `Text` & URL Normalization
- `shap_data` stores a JSON string (`{"Transaction Count": 0.12, ...}`) as `Text` so it works identically on both SQLite and PostgreSQL without dialect-specific column types.
- `_normalize_database_url()` in `config.py` converts cloud `postgres://` and `postgresql://` URLs → `postgresql+psycopg2://` for SQLAlchemy 2.0, while `pool_pre_ping=True` and `pool_recycle=300` prevent dropped SSL connections on serverless cloud hosts like Neon.

---

## 5. Feature-by-Feature Deep Dive: Method, Logic & Rationale

### 5.1 Authentication & Per-User Data Isolation
- **Files:** `backend/auth.py`, `backend/security.py`, `backend/schemas_auth.py`
- **Endpoints:** `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- **Logic:**
  - Registration enforces unique `email` (`EmailStr`) and `username` (`3–64` chars), password length `>= 6`, and stores a salted `bcrypt` hash via `passlib.context.CryptContext`.
  - Login returns a signed `HS256` JWT (`{"sub": str(user.id), "exp": ...}`, default `60 min`).
  - **Every scan, history, flag, and AI explain route** requires `CurrentUserDep` and enforces `WalletScan.user_id == current_user.id` — preventing one user from viewing, flagging, or generating reports for another user's scans.

---

### 5.2 Live Blockchain Data Collection (`data_collection.py`)
- **Ethereum (`get_eth_transactions`):**
  - Calls Etherscan **V2 API** (`https://api.etherscan.io/v2/api`, `chainid=1`, `module=account`, `action=txlist`, `sort=desc`, `offset=MAX_TX_FETCH` default `200`).
  - Converts Wei → ETH (`int(value) / 1e18`) and Unix timestamps → UTC `datetime`.
- **Bitcoin (`get_btc_transactions`):**
  - Calls **BlockCypher API** (`https://api.blockcypher.com/v1/btc/main/addrs/{wallet_address}/full`, `limit=200`, optional `BLOCKCYPHER_API_TOKEN`).
  - Sums satoshis across matching outputs (or inputs if the wallet is the sender) and converts Satoshis → BTC (`total_satoshis / 1e8`).
- **Why async `httpx`?** Fetching external blockchain explorer JSON takes 200 ms–5 s; async HTTP keeps FastAPI free to handle concurrent requests without blocking worker threads.

---

### 5.3 Behavioral Feature Engineering — Exact 9 Features (`feature_engineering.py`)
Transforms raw transaction lists into a fixed 9-element numeric vector `TransactionFeatures`:

| # | Feature | Exact Formula / Logic in Code | Fraud Signal It Captures |
| :---: | :--- | :--- | :--- |
| 1 | `transaction_count` | Number of transactions with `value > 0` | Sample size / burner vs. active wallet |
| 2 | `avg_transaction_value` | $\frac{1}{n}\sum v_i$ | Typical transfer magnitude |
| 3 | `max_transaction_value` | $\max(v_i)$ | Single sudden drain or whale spike |
| 4 | `std_transaction_value` | $\sqrt{\frac{1}{n}\sum (v_i - \bar{v})^2}$ (`0` if $n \le 1$) | Erratic vs. steady transfer behavior |
| 5 | `transaction_frequency` | $n / \max(\text{span\_days},\ 1.0)$ | Activity intensity (tx/day) |
| 6 | `active_time_span` | $\max\!\big((t_{\max} - t_{\min}) / 86400,\ 1.0\big)$ days | Short-lived mule/drain wallet vs. long history |
| 7 | `large_transaction_ratio` | $\frac{\#\{v_i > 2 \cdot \bar{v}\}}{n}$ | Concentration of abnormally large transfers |
| 8 | `burst_transaction_activity` | **1-hour sliding window:** $\frac{\max_{\text{1h window count}}}{n}$ | Automated drains, phishing sweeps, rapid forwarding |
| 9 | `incoming_outgoing_ratio` | $n_{\text{in}} / n_{\text{out}}$ (or `float(n_in)` if $n_{\text{out}}=0$) | One-way collection scam wallets vs. balanced wallets |

- **Why a two-pointer sliding window for Burst Activity?** Sorting timestamps is $O(n \log n)$ and the two-pointer `left`/`right` scan checks *every* continuous 1-hour interval in $O(n)$ — catching bursts even when they straddle clock-hour boundaries (unlike naive hourly bucketing).
- **Why behavior features instead of raw hashes?** Raw addresses and transaction hashes don't generalize to *new* unseen scam wallets; behavioral statistics generalize across both Ethereum and Bitcoin.

---

### 5.4 Calibrated Dual Gradient-Boosted Ensemble (`train_model.py`, `model_loader.py`)
- **Base Models:**
  - **XGBoost (`XGBClassifier`):** `n_estimators=200`, `max_depth=4`, `learning_rate=0.05`, `eval_metric="logloss"`, `scale_pos_weight = n_neg / max(n_pos, 1)` (handles class imbalance).
  - **LightGBM (`LGBMClassifier`):** `n_estimators=200`, `max_depth=4`, `learning_rate=0.05`, `is_unbalance=True`.
- **Probability Calibration:**
  - Both models are wrapped in **`CalibratedClassifierCV(base, cv=3, method="isotonic")`**.
  - **Why calibrate?** Raw boosted-tree probabilities are often pushed too close to `0` or `1` (overconfident). Isotonic calibration aligns predicted scores with true empirical probabilities so `0.70` genuinely represents ~70% risk.
- **Ensemble & Risk Tier Logic:**
  $$p_{\text{final}} = \frac{p_{\text{XGB}} + p_{\text{LGB}}}{2}$$
  - $p_{\text{final}} < 0.30$ → **`Low Risk`**
  - $0.30 \le p_{\text{final}} \le 0.70$ → **`Medium Risk`**
  - $p_{\text{final}} > 0.70$ → **`High Risk`**
- **Why XGBoost + LightGBM instead of one model?** XGBoost builds trees depth-wise while LightGBM builds trees leaf-wise. Averaging both reduces variance and smooths over either model's single-split quirks.

---

### 5.5 Local Explainability via SHAP (`model_loader.py`)
- **Logic:**
  1. Because `CalibratedClassifierCV` wraps the tree estimators, `__init__()` unwraps the underlying tree models via `calibrated_classifiers_[0].estimator`.
  2. Builds `shap.TreeExplainer` for both XGBoost and LightGBM at startup (fast exact TreeSHAP algorithm).
  3. On every prediction, computes both SHAP vectors, averages them element-wise (`np.mean([xgb_shap, lgb_shap], axis=0)`), and maps each value to `FEATURE_NAMES`.
  4. Saves the JSON string in `wallet_scans.shap_data`.
- **Interpretation rule:** **Positive** SHAP values pushed the risk score *up*; **negative** SHAP values pulled it *down*; magnitude indicates relative weight.

---

### 5.6 RAG-Powered Plain-English AI Risk Report (`rag.py`, `explain.py`, `report.js`)
- **Endpoint:** `POST /scan/{scan_id}/explain`
- **Knowledge Base (`backend/knowledge/`):** 4 concise domain playbooks, each structured identically with **Signs**, **Innocent explanations**, and **Check**:
  - `brust.md` — Burst activity
  - `collection.md` — Scam collection wallet
  - `large.md` — Sudden large transfers
  - `passthrough.md` — Pass-through or mule wallet
- **Exact Pipeline (SHAP → Retrieve → Anonymize → Generate → Cite):**
  1. Load the saved scan owned by `user.id` and parse `shap_data`.
  2. Pick the **top 5 features** by absolute SHAP impact: `sorted(shap.items(), key=lambda x: abs(x[1]), reverse=True)[:5]`.
  3. Extract only the **positive contributors** (`raised = [name for name, val in top if val > 0]`).
  4. Query ChromaDB (`rag.search("Wallet fraud patterns involving " + ", ".join(raised or ["normal activity"]), k=3)`).
  5. **Privacy Redaction:** Build the LLM payload with **numeric features, blockchain name, risk level, probability, and top SHAP weights ONLY** — **zero wallet address, zero username, zero email** ever leave the server.
  6. Call `ChatOpenAI(..., temperature=0.2, timeout=60)` with a strict anti-hallucination & compliance prompt:
     - *Never change or second-guess the ML score.*
     - *Never declare the wallet "fraudulent" — explain indicators and innocent explanations.*
     - *Cite retrieved notes like `[1]` only when relevant.*
     - *Stay under 200 words: summary, main factors, and manual checks.*
  7. Return `{ report, sources }` where `sources` displays exact consulted note titles.
- **Why RAG + strict prompt instead of asking an LLM directly?**
  - Without **ML + SHAP**, an LLM guesses risk from raw numbers poorly and inconsistently.
  - Without **RAG**, an LLM misses balanced domain nuances (like exchange hot wallets or donation addresses).
  - Without **anonymization**, sending wallet addresses leaks sensitive investigation subjects to third-party APIs.

---

### 5.7 Batch Screening, Analyst Feedback & Active Learning
- **Batch CSV Scan (`POST /scan-batch`):** Accepts uploaded CSV (`wallet_address`, optional `blockchain` auto-inferred via `0x` prefix → `ethereum`, else `bitcoin`), processes each row through the exact same live fetch → feature → ensemble → SHAP pipeline, commits valid scans, and returns `{ successful, failed }` so one bad wallet never aborts the whole batch.
- **Analyst Feedback (`POST /flag-scan/{scan_id}`):** Owners mark a scan as `1` (Confirmed Fraud) or `0` (False Positive), stored in `wallet_scans.user_feedback`.
- **Retraining (`POST /retrain` → `train_model.py`):** Reloads base CSV + tries to load feedback rows from PostgreSQL, retrains calibrated XGBoost & LightGBM, overwrites `.pkl` models, and hot-reloads `_fraud_model_instance` in memory via `reload_model()`.

---

### 5.8 Port Separation & Static Cache Control (`main.py`)
- **Dedicated port `8001`:** Prevents collision and shared browser cache with CollabHub (`8000`).
- **`disable_static_cache` middleware:** Sends `Cache-Control: no-store, no-cache, must-revalidate` and `Pragma: no-cache` for `/`, `.html`, `.js`, and `.css` so browsers never serve stale `304 Not Modified` assets when switching local apps.
- **Frontend `← Back` button:** Added inside the AI Risk Report view so analysts can cleanly return after reading generated reports.

---

## 6. Honest Code Audit Findings & Real Limitations

> Knowing your own system's exact gaps — and how to fix them — is what separates a senior GenAI engineer from someone just reciting buzzwords.

| Finding | Exact Evidence in Code | Impact | Fix / Upgrade Path |
| :--- | :--- | :--- | :--- |
| **1. Active-learning SQL column mismatch *(real bug)*** | `train_model.py` selects `active_time_span`, `large_transaction_ratio`, and `incoming_outgoing_ratio` from `wallet_scans`, **but those 3 columns are missing from `WalletScan` in `database.py`**. | `/retrain` catches the SQL error, logs a warning, and ignores `user_feedback` rows instead of learning from them. | Add those 3 `Float` columns to `WalletScan` (default `0.0`), save them in `/scan-wallet` & `/scan-batch`, and run `migrate_db.py`. |
| **2. Tiny real seed dataset (synthetic expansion)** | `backend/data/wallet_dataset.csv` currently has only **2 real labeled rows** (`1` benign, `1` fraud). | `train_model.py` triggers its `60` benign + `40` fraud **synthetic generator** (`rng=42`), so model accuracy reflects synthetic separation, not real mainnet fraud benchmarks. | Replace with a real labeled dataset (e.g., **Elliptic Bitcoin Dataset** or verified **Etherscan phishing labels** / CryptoScamDB). |
| **3. Address format validation** | `ScanWalletRequest` checks only `min_length=4, max_length=128` — relies on upstream Etherscan/BlockCypher to reject invalid addresses. | Random invalid strings waste an external API call before returning `400`. | Add strict regex/checksum validators (`^0x[a-fA-F0-9]{40}$` / EIP-55 for ETH; Base58/Bech32 `bc1...` for BTC). |
| **4. `/retrain` authorization** | Comment in `main.py` notes: `# In production, require admin role here.` | Any logged-in user can currently trigger retraining. | Add an `is_admin` / `role` check on `User` before allowing `POST /retrain`. |
| **5. `BTC` tx value direction heuristic** | `data_collection.py` sums matching outputs first and falls back to inputs only if outputs equal `0`; `incoming_outgoing_ratio` compares `sender == wallet_address` using `inputs[0]`. | Complex multi-input Bitcoin UTXO transactions can distort value/direction features. | Compute net wallet delta (`sum(matching_outputs) - sum(matching_inputs)`) for accurate BTC flow features. |
| **6. Tiny static RAG knowledge base** | `backend/knowledge/` has `4` concise markdown notes (including typo filename `brust.md`). | Retrieval always picks 3 of 4 notes regardless of query specificity. | Expand knowledge base with 20–50 curated typologies (mixers, peel chains, drainer contracts, bridge exploits, OFAC patterns) + hybrid reranking. |
| **7. Single-fold SHAP explainer** | `model_loader.py` runs `TreeExplainer` on `calibrated_classifiers_[0].estimator` only. | Explains 1 of the 3 CV fold models rather than averaging SHAP across all 3 folds. | Average `TreeExplainer` outputs across all 3 `calibrated_classifiers_`. |
| **8. `dashboard.html` card placement** | The `AI Risk Report` `<section class="grid">` sits between `<aside class="sidebar">` and `<main class="main">` instead of inside `<main>`. | Renders as a tall middle column alongside the dashboard (visible in screenshot above), squeezing Transaction Stats & Scan History. | Move that `<section>` inside `<main class="main">` right below `xai-section` for a crisp full-width layout. |

---

## 7. Security & Privacy Matrix

| Control | Implementation | What It Protects Against |
| :--- | :--- | :--- |
| **Password hashing** | `passlib[bcrypt]` salted hashes | Credential theft / rainbow tables |
| **JWT Bearer Auth** | `HS256` signed tokens (`60 min` TTL) | Unauthorized access to scanning & history |
| **Per-user data isolation** | `WalletScan.user_id == current_user.id` on reads, flags, and reports | Cross-user data leaks (IDOR) |
| **LLM Data Minimization** | `explain.py` strips `wallet_address`, `username`, and `email` before calling the LLM | Third-party AI provider PII/subject exposure |
| **No-second-guessing guardrail** | System prompt forbids altering risk score or declaring guilt | Defamation / compliance risk & hallucinated verdicts |
| **Environment secrets** | `backend/.env` for DB URL, Etherscan, BlockCypher, and LLM keys | Hardcoded credentials in source code |
| **Static cache busting** | `Cache-Control: no-store` middleware + dedicated port `8001` | Cross-app browser cache collisions (`304 Not Modified`) |

---

## 8. Quick Interview Cheat Sheet (Technical HR)

### 30-Second Pitch
> *"FraudGuard is an end-to-end blockchain wallet risk analyzer built with FastAPI, PostgreSQL (Neon), XGBoost + LightGBM, SHAP, ChromaDB, and LangChain. Given an Ethereum or Bitcoin address, it asynchronously pulls up to 200 live transactions, engineers 9 behavioral features including a 1-hour sliding-window burst metric, and scores the wallet using isotonically calibrated XGBoost and LightGBM models. TreeSHAP explains which features pushed the risk up or down, and a privacy-preserving RAG pipeline pairs those top positive SHAP factors with retrieved fraud-pattern playbooks to generate a cited `<200`-word analyst report — without ever sending the wallet address or user identity to the LLM."*

### 6 Tough Questions & Strong Answers
1. **Why not just send raw transactions directly to an LLM?**
   LLMs are expensive, slow, inconsistent at numeric thresholds, and can't provide calibrated probabilities or mathematically sound attribution. Using **ML for scoring**, **SHAP for attribution**, and **RAG + LLM strictly for explanation** gives speed, reproducibility, and defensibility.
2. **Why wrap XGBoost and LightGBM in `CalibratedClassifierCV(method="isotonic")`?**
   Gradient-boosted trees optimize ranking/log-loss but can output overconfident extreme probabilities. Isotonic calibration maps raw scores to reliable empirical probabilities so our `0.3` / `0.7` risk thresholds mean something real.
3. **Why pin `tokenizers<1.0` in `requirements.txt`?**
   `chromadb` 1.5.x's local ONNX embedding pipeline calls `enable_truncation()`, which was removed in `tokenizers 1.0.0`, causing `502` failures on `/scan/{scan_id}/explain`. Pinning `tokenizers<1.0` (`0.23.3`) keeps local embeddings working cleanly.
4. **How do you protect privacy when calling an external LLM?**
   In `explain.py`, only numeric behavioral aggregates, blockchain name, risk level, probability, and top 5 SHAP weights are sent to the LLM — **never the wallet address, user ID, username, or email**.
5. **What does SHAP actually tell the analyst?**
   Each feature's signed contribution relative to the model baseline: positive pushes the fraud probability **up**, negative pulls it **down**, and absolute magnitude shows strength. Our RAG step queries fraud patterns specifically for the **positive** SHAP factors.
6. **What is the #1 improvement you'd make before taking this to production?**
   First, replace the 2-row CSV + synthetic expansion with a real labeled dataset (such as Elliptic / verified phishing addresses) and measure real-world precision/recall/ROC-AUC. Second, persist the 3 missing columns on `WalletScan` so the active-learning loop genuinely trains on analyst `user_feedback`, and gate `/retrain` behind admin privileges.
