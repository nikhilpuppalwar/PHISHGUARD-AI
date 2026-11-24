# PhishGuard AI — LLM Engine & Database Credentials Guide

> **Environment file location**: `Backend/.env`  
> **Template**: `Backend/.env.example`  
> Never commit your `.env` file to version control.

---

## Table of Contents

1. [Quick Setup Checklist](#1-quick-setup-checklist)
2. [Environment File Structure](#2-environment-file-structure)
3. [JWT Authentication](#3-jwt-authentication)
4. [Database Credentials & Storage](#4-database-credentials--storage)
   - [MongoDB (Primary)](#41-mongodb-primary)
   - [SQLite (Fallback & Auth)](#42-sqlite-fallback--auth)
   - [ChromaDB (Vector Memory Store)](#43-chromadb-vector-memory-store)
5. [LLM Engine Credentials](#5-llm-engine-credentials)
   - [Google Gemini](#51-google-gemini)
   - [Groq](#52-groq)
   - [OpenRouter](#53-openrouter)
   - [Anthropic Claude](#54-anthropic-claude)
   - [OpenAI / ChatGPT](#55-openai--chatgpt)
   - [Ollama (Local — Free & Offline)](#56-ollama-local--free--offline)
   - [Hugging Face Inference](#57-hugging-face-inference)
6. [Threat Intelligence API Keys](#6-threat-intelligence-api-keys)
   - [Google Safe Browsing](#61-google-safe-browsing)
   - [VirusTotal](#62-virustotal)
   - [Demo / Offline Mode](#63-demo--offline-mode)
7. [How the LLM Gateway Works](#7-how-the-llm-gateway-works)
8. [Adding Credentials via Web UI](#8-adding-credentials-via-web-ui)
9. [Complete .env Template](#9-complete-env-template)
10. [Security Best Practices & Verification Commands](#10-security-best-practices--verification-commands)

---

## 1. Quick Setup Checklist

| Step | Action | Required? |
|---|---|---|
| 1 | Copy `Backend/.env.example` to `Backend/.env` | **Yes** |
| 2 | Set a strong `SECRET_KEY` for JWT session signing | **Yes** |
| 3 | Configure `MONGODB_URI` (`mongodb://127.0.0.1:27017`) | **Yes** |
| 4 | Add `GEMINI_API_KEY` or `OPENAI_API_KEY` | Recommended |
| 5 | Configure Threat Intel keys (`GOOGLE_SAFE_BROWSING_API_KEY`, `VIRUSTOTAL_API_KEY`) | Optional (use `DEMO_INTEL_MODE=true` for local dev) |

---

## 2. Environment File Structure

Configuration is managed by `pydantic-settings` via `Backend/app/config.py`.

```
PhishGuard AI/
├── Backend/
│   ├── .env                 # Real secrets (gitignored)
│   ├── .env.example         # Version-controlled template
│   └── app/
│       ├── config.py        # Central Settings definition
│       ├── database/        # MongoDB & SQLite connection managers
│       └── services/
│           ├── llm_gateway.py      # Unified multi-LLM dispatcher
│           ├── genai_service.py    # GenAI prompt formatting & output layer
│           └── threat_intel.py     # VirusTotal & Google Safe Browsing
```

---

## 3. JWT Authentication

Tokens are generated and validated on every protected API route (`/api/threat/*`, `/api/profile/*`, `/api/feedback/*`).

```ini
# --- JWT Authentication ---
SECRET_KEY=phishguard_ai_secure_development_secret_key_2025_mdm_capstone
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080   # 7 days
```

- Generate a production secret key:
  ```powershell
  py -3.13 -c "import secrets; print(secrets.token_hex(32))"
  ```

---

## 4. Database Credentials & Storage

PhishGuard AI operates a resilient **dual-database + vector memory** architecture:

| Database | Logo | Storage Tier | Port / Location | Security & Status |
| :--- | :---: | :--- | :--- | :--- |
| **MongoDB** | <img src="./Frontend/src/assets/provider_logo/mongodb.svg" width="24" height="24" /> | Primary Threat Documents & Cache | Port `27017` / `phishguard_ai` | 24h TTL cache, TLS auth |
| **SQLite** | <img src="./Frontend/src/assets/provider_logo/sqlite.svg" width="24" height="24" /> | User Auth & Encrypted Keys | `Backend/phishguard.db` | AES-128 Fernet encrypted |
| **ChromaDB** | <img src="./Frontend/src/assets/provider_logo/chromadb.svg" width="24" height="24" /> | Vector Embeddings & Dual RAG | `Backend/storage/user_profile_rag/` | Embedded local vector store |

### 4.1 MongoDB (Primary) <img src="./Frontend/src/assets/provider_logo/mongodb.svg" width="20" height="20" align="right" />
- **Used for**: Full threat analysis documents, intelligence cache (24h TTL), user incident histories, telemetry.
- **Default Port**: `27017`
- **Database Name**: `phishguard_ai`
```ini
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB_NAME=phishguard_ai
```
- **Local Service Check (PowerShell)**:
  ```powershell
  Get-Service -Name MongoDB
  Start-Service -Name MongoDB
  ```
- **Cloud (MongoDB Atlas)**:
  ```ini
  MONGODB_URI=mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
  MONGODB_DB_NAME=phishguard_ai
  ```

### 4.2 SQLite (Fallback & Auth) <img src="./Frontend/src/assets/provider_logo/sqlite.svg" width="20" height="20" align="right" />
- **Used for**: User registration/auth credentials (`users` table), system settings, dynamic LLM provider keys (`llm_credentials` table).
- **Location**: `Backend/phishguard.db`
- **Security**: AES-128 Fernet encryption for API keys at rest.
```ini
DATABASE_URL=sqlite:///./phishguard.db
```

### 4.3 ChromaDB (Vector Memory Store) <img src="./Frontend/src/assets/provider_logo/chromadb.svg" width="20" height="20" align="right" />
- **Used for**: Dual-Memory RAG (Incident RAG & User Profile RAG).
- **Location**: `Backend/storage/user_profile_rag/`
- **Authentication**: Fully local and embedded; zero credentials required.

---

## 5. LLM Engine Credentials

The system connects to **7 supported LLM backends** through `Backend/app/services/llm_gateway.py`. All provider logos are optimized with light and dark theme contrast adaptability:

| Provider | Logo | Light Theme | Dark Theme | November 2026 Recommended Model |
| :--- | :---: | :---: | :---: | :--- |
| **Google Gemini** | <img src="./Frontend/src/assets/provider_logo/google-gemini-icon.svg" width="24" height="24" /> | Quad-color gradient | Quad-color gradient | `gemini-3.8-flash` (Default) |
| **OpenAI** | <img src="./Frontend/src/assets/provider_logo/openai-icon.svg" width="24" height="24" /> | Emerald `#10A37F` | Pure White `#FFFFFF` | `gpt-4o` / `o3-mini` |
| **Groq** | <img src="./Frontend/src/assets/provider_logo/groq-ai-icon.svg" width="24" height="24" /> | Electric Orange `#F55036` | Electric Orange `#F55036` | `openai/gpt-oss-120b` |
| **OpenRouter** | <img src="./Frontend/src/assets/provider_logo/openrouter-color.svg" width="24" height="24" /> | Indigo `#4F46E5` | Neon Lime `#C8FF00` | `anthropic/claude-3.5-sonnet` |
| **Anthropic Claude** | <img src="./Frontend/src/assets/provider_logo/anthropic.svg" width="24" height="24" /> | Coral Terracotta `#D97757` | Coral Terracotta `#D97757` | `claude-sonnet-5-5` |
| **Ollama (Local AI)** | <img src="./Frontend/src/assets/provider_logo/ollama-color.svg" width="24" height="24" /> | Dark Slate `#111827` | Pure White `#FFFFFF` | `gemma4` / `llama3.1` |
| **Hugging Face** | <img src="./Frontend/src/assets/provider_logo/huggingface-color.svg" width="24" height="24" /> | Yellow Emoji `#FFD21E` | Yellow Emoji `#FFD21E` | `meta-llama/Llama-3.3-70B-Instruct` |

### 5.1 Google Gemini (Recommended Default) <img src="./Frontend/src/assets/provider_logo/google-gemini-icon.svg" width="20" height="20" align="right" />
- **Key Source**: [Google AI Studio](https://aistudio.google.com/app/apikey)
- **Supported Models**: `gemini-3.8-flash` (recommended default), `gemini-3.1-pro`, `gemini-3.5-flash-lite`
- **Config**:
  ```ini
  GEMINI_API_KEY=AIzaSy...
  ```

### 5.2 Groq (Ultra-Low Latency) <img src="./Frontend/src/assets/provider_logo/groq-ai-icon.svg" width="20" height="20" align="right" />
- **Key Source**: [Groq Console](https://console.groq.com/keys)
- **Base URL**: `https://api.groq.com/openai/v1`
- **Supported Models**: `openai/gpt-oss-120b` (recommended default), `openai/gpt-oss-20b`, `llama-3.3-70b-versatile`, `llama-3.1-8b-instant`
- **Setup**: Configured dynamically via Settings -> AI Engine with Fernet key encryption.

### 5.3 OpenRouter (Multi-Model Gateway) <img src="./Frontend/src/assets/provider_logo/openrouter-color.svg" width="20" height="20" align="right" />
- **Key Source**: [OpenRouter](https://openrouter.ai/keys)
- **Base URL**: `https://openrouter.ai/api/v1`
- **Supported Models**: `anthropic/claude-3.5-sonnet`, `deepseek/deepseek-chat`, `openai/gpt-4o`, `google/gemini-2.0-flash-exp:free`

### 5.4 Anthropic Claude <img src="./Frontend/src/assets/provider_logo/anthropic.svg" width="20" height="20" align="right" />
- **Key Source**: [Anthropic Console](https://console.anthropic.com/settings/keys)
- **Base URL**: `https://api.anthropic.com/v1`
- **Supported Models**: `claude-sonnet-5-5` (recommended default), `claude-opus-5-5`, `claude-haiku-5-5`, `claude-3-5-sonnet-20241022`

### 5.5 OpenAI / ChatGPT <img src="./Frontend/src/assets/provider_logo/openai-icon.svg" width="20" height="20" align="right" />
- **Key Source**: [OpenAI Platform](https://platform.openai.com/api-keys)
- **Supported Models**: `gpt-4o` (recommended default), `gpt-4o-mini`, `o1`, `o3-mini`, `chatgpt-4o-latest`
- **Config**:
  ```ini
  OPENAI_API_KEY=sk-proj-...
  ```

### 5.6 Ollama (Local — Free & Offline) <img src="./Frontend/src/assets/provider_logo/ollama-color.svg" width="20" height="20" align="right" />
- **Key Source**: None (Open-source self-hosted, zero credentials required)
- **Install & Run**:
  ```powershell
  ollama run gemma4
  ```
- **Base URL**: `http://localhost:11434` (SSRF protected)
- **Supported Models**: `gemma4` (recommended starting model), `qwen3.8`, `llama3.1`, `mistral`, `phi4`

### 5.7 Hugging Face Inference <img src="./Frontend/src/assets/provider_logo/huggingface-color.svg" width="20" height="20" align="right" />
- **Key Source**: [Hugging Face Access Tokens](https://huggingface.co/settings/tokens)
- **Base URL**: `https://api-inference.huggingface.co/models`
- **Supported Models**: `meta-llama/Llama-3.3-70B-Instruct` (recommended default), `mistralai/Mistral-7B-Instruct-v0.3`, `Qwen/Qwen2.5-72B-Instruct`

---

## 6. Threat Intelligence API Keys

### 6.1 Google Safe Browsing
- **Key Source**: [Google Cloud Console](https://console.cloud.google.com/) (Enable **Safe Browsing API v4**)
- **Quota**: 10,000 lookups/day (Free tier)
```ini
GOOGLE_SAFE_BROWSING_API_KEY=AIzaSy...
```

### 6.2 VirusTotal
- **Key Source**: [VirusTotal API](https://www.virustotal.com/gui/my-apikey)
- **Quota**: 4 requests/min, 500 requests/day (Public API tier)
```ini
VIRUSTOTAL_API_KEY=0123456789abcdef...
```

### 6.3 Demo / Offline Mode
```ini
DEMO_INTEL_MODE=true
```
- When `DEMO_INTEL_MODE=true`, PhishGuard AI simulates threat intel lookups for safe local testing without consuming API quota or requiring valid API keys.
- Set to `false` for live threat intel lookups in staging or production.

---

## 7. How the LLM Gateway Works

The gateway resolves models dynamically at runtime with 4-level fallback:

```mermaid
flowchart TD
    Req["Threat Analysis Request"] --> GW["LLM Gateway\n(llm_gateway.py)"]
    GW --> CheckDB{"Active UI Credential\nin SQLite?"}
    CheckDB -- Yes --> ExecCustom["Execute Provider (Groq, Claude, Ollama, etc.)"]
    CheckDB -- No --> CheckGemini{"GEMINI_API_KEY\nin .env?"}
    CheckGemini -- Yes --> ExecGemini["Execute Gemini 2.0 Flash"]
    CheckGemini -- No --> CheckOpenAI{"OPENAI_API_KEY\nin .env?"}
    CheckOpenAI -- Yes --> ExecOpenAI["Execute GPT-4o-mini"]
    CheckOpenAI -- No --> Fallback["Deterministic Rule-Based Fallback\n(Zero Token Cost / Fully Offline)"]
    
    ExecCustom --> Out["Evidence-Grounded Defense Report"]
    ExecGemini --> Out
    ExecOpenAI --> Out
    Fallback --> Out
```

---

## 8. Adding Credentials via Web UI

Rather than restarting the backend server to load environment changes, you can manage dynamic credentials via the frontend interface:

1. Log into PhishGuard AI (`http://localhost:5173`).
2. Navigate to **Settings** -> **AI Engine** tab.
3. Select any supported provider (**Google Gemini**, **Groq**, **OpenRouter**, **Anthropic Claude**, **OpenAI**, **Ollama**, or **Hugging Face**).
4. Enter your API Key and target model.
5. Click **Test Connection** (measures live round-trip latency in milliseconds).
6. Click **Save & Activate** to make it the active engine instantly across all future threat scans.

---

## 9. Complete `.env` Template

Save this template as [`Backend/.env`](file:///d:/WebSites/PhishGuard%20AI/Backend/.env):

```ini
# ==============================================================================
# PhishGuard AI - Environment Configuration
# ==============================================================================

# ----------------- JWT Authentication -----------------
SECRET_KEY=phishguard_ai_secure_development_secret_key_2025_mdm_capstone
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# ----------------- Database Storage -----------------
# Primary MongoDB Connection
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB_NAME=phishguard_ai

# Fallback & Auth SQLite Connection
DATABASE_URL=sqlite:///./phishguard.db

# ----------------- External Threat Intelligence -----------------
GOOGLE_SAFE_BROWSING_API_KEY=
VIRUSTOTAL_API_KEY=
DEMO_INTEL_MODE=true

# ----------------- Generative AI Providers -----------------
GEMINI_API_KEY=
OPENAI_API_KEY=
```

---

## 10. Security Best Practices & Verification Commands

### Test Database Connections
```powershell
$env:PYTHONPATH = "d:\WebSites\PhishGuard AI\Backend"
py -3.13 -c "from app.database.mongodb import MongoDBManager; m = MongoDBManager(); print('MongoDB Connected:', m.db is not None)"
py -3.13 -c "from app.database.database import engine; print('SQLite Connected:', engine.connect().connection is not None)"
```

### Test LLM Connection (via Python CLI)
```powershell
$env:PYTHONPATH = "d:\WebSites\PhishGuard AI\Backend"
py -3.13 -c "from app.services.llm_gateway import llm_service; print(llm_service.test_connection('gemini', 'gemini-2.0-flash', 'YOUR_KEY_HERE'))"
```

### Safety Rules
1. **Never commit `.env`**: Confirm `.env` is listed inside `.gitignore`.
2. **Quota limits**: Free public tiers of VirusTotal and Google Safe Browsing should be protected with MongoDB caching (`24-hour TTL`), which is already enabled by default.
3. **Air-Gapped Operation**: If running in an isolated or classified environment, set `DEMO_INTEL_MODE=true` and choose **Ollama** with `llama3.2` to eliminate external network calls.
