import time
import json
import re
import urllib.request
import urllib.error
import urllib.parse
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.config import settings
from app.models.meta import LLMCredential
from app.services.crypto_service import decrypt_key, encrypt_key, mask_key

# ------------------------------------------------------------------------------
# November 2026 Provider Catalog & Curated Recommendations
# ------------------------------------------------------------------------------
PROVIDER_CATALOG = {
    "gemini": {
        "name": "Google Gemini",
        "default_model": "gemini-3.8-flash",
        "models": [
            {
                "id": "gemini-3.8-flash",
                "name": "Gemini 3.8 Flash",
                "category": "Best Overall",
                "context_window": 1048576,
                "description": "Recommended default. High-speed multimodal intelligence with leading threat reasoning and low latency.",
                "is_recommended": True
            },
            {
                "id": "gemini-3.5-flash-lite",
                "name": "Gemini 3.5 Flash-Lite",
                "category": "Fast & Economical",
                "context_window": 1048576,
                "description": "Ultra-lightweight and cost-optimized for high-volume automated triage.",
                "is_recommended": True
            },
            {
                "id": "gemini-3.1-pro",
                "name": "Gemini 3.1 Pro",
                "category": "Advanced Reasoning",
                "context_window": 2097152,
                "description": "State-of-the-art DeepMind reasoning for deep multi-agent cyber forensics.",
                "is_recommended": True
            },
            {
                "id": "gemini-2.0-flash",
                "name": "Gemini 2.0 Flash",
                "category": "Fast & Economical",
                "context_window": 1048576,
                "description": "Stable fallback flash model with high-throughput JSON generation.",
                "is_recommended": False
            }
        ],
        "requires_key": True,
        "base_url": None,
        "description": "Google DeepMind frontier multimodal models with native structured JSON output."
    },
    "openai": {
        "name": "ChatGPT / OpenAI",
        "default_model": "gpt-4o",
        "models": [
            {
                "id": "gpt-4o",
                "name": "GPT-4o",
                "category": "Best Overall",
                "context_window": 128000,
                "description": "Flagship omni model with balanced speed and high-precision structured security analysis.",
                "is_recommended": True
            },
            {
                "id": "gpt-4o-mini",
                "name": "GPT-4o Mini",
                "category": "Fast & Economical",
                "context_window": 128000,
                "description": "Fast, cost-efficient model for routine inbound phishing message scans.",
                "is_recommended": True
            },
            {
                "id": "o1-mini",
                "name": "OpenAI o1-mini",
                "category": "Advanced Reasoning",
                "context_window": 128000,
                "description": "Dedicated chain-of-thought model for complex social-engineering deconstructions.",
                "is_recommended": True
            },
            {
                "id": "o1",
                "name": "OpenAI o1",
                "category": "Advanced Reasoning",
                "context_window": 200000,
                "description": "Maximum reasoning capability for advanced persistent threat attribution.",
                "is_recommended": False
            }
        ],
        "base_url": "https://api.openai.com/v1",
        "requires_key": True,
        "description": "OpenAI production models supporting strict JSON schemas and reliable security classifications."
    },
    "groq": {
        "name": "Groq",
        "default_model": "openai/gpt-oss-120b",
        "models": [
            {
                "id": "openai/gpt-oss-120b",
                "name": "GPT-OSS 120B (Groq LPU)",
                "category": "Best Overall",
                "context_window": 131072,
                "description": "High-capacity open weights model hosted on Groq LPUs for near-instant inference.",
                "is_recommended": True
            },
            {
                "id": "llama-3.1-8b-instant",
                "name": "Llama 3.1 8B Instant",
                "category": "Fast & Economical",
                "context_window": 131072,
                "description": "Sub-100ms ultra-fast scanning for real-time edge filtering.",
                "is_recommended": True
            },
            {
                "id": "llama-3.3-70b-versatile",
                "name": "Llama 3.3 70B Versatile",
                "category": "Advanced Reasoning",
                "context_window": 131072,
                "description": "State-of-the-art open weights model with exceptional cybersecurity comprehension.",
                "is_recommended": True
            },
            {
                "id": "openai/gpt-oss-20b",
                "name": "GPT-OSS 20B (Groq LPU)",
                "category": "Fast & Economical",
                "context_window": 65536,
                "description": "Lightweight open-architecture model for high-concurrency environments.",
                "is_recommended": False
            }
        ],
        "base_url": "https://api.groq.com/openai/v1",
        "requires_key": True,
        "description": "Ultra-low-latency LPU inference for Meta Llama and open-source models."
    },
    "openrouter": {
        "name": "OpenRouter",
        "default_model": "anthropic/claude-3.5-sonnet",
        "models": [
            {
                "id": "anthropic/claude-3.5-sonnet",
                "name": "Claude 3.5 Sonnet (via OpenRouter)",
                "category": "Best Overall",
                "context_window": 200000,
                "description": "Top-tier benchmark performance in text extraction and deception detection.",
                "is_recommended": True
            },
            {
                "id": "deepseek/deepseek-chat",
                "name": "DeepSeek V4.1 Flash",
                "category": "Fast & Economical",
                "context_window": 64000,
                "description": "High throughput, ultra-competitive token pricing for automated security pipelines.",
                "is_recommended": True
            },
            {
                "id": "deepseek/deepseek-r1",
                "name": "DeepSeek R1",
                "category": "Advanced Reasoning",
                "context_window": 64000,
                "description": "Open reasoning model excelling at multi-step forensic attack reconstruction.",
                "is_recommended": True
            },
            {
                "id": "meta-llama/llama-3.3-70b-instruct",
                "name": "Llama 3.3 70B Instruct",
                "category": "Best Overall",
                "context_window": 131072,
                "description": "Direct OpenRouter access to Meta's flagship model.",
                "is_recommended": False
            },
            {
                "id": "google/gemini-2.0-flash-exp:free",
                "name": "Gemini 2.0 Flash (Free Tier)",
                "category": "Fast & Economical",
                "context_window": 1048576,
                "description": "Zero-cost testing endpoint provided via OpenRouter community tier.",
                "is_recommended": False
            }
        ],
        "base_url": "https://openrouter.ai/api/v1",
        "requires_key": True,
        "description": "Unified universal gateway to Claude, DeepSeek, Llama, and Gemini models."
    },
    "claude": {
        "name": "Anthropic Claude",
        "default_model": "claude-sonnet-5-5",
        "models": [
            {
                "id": "claude-sonnet-5-5",
                "name": "Claude Sonnet 5.5",
                "category": "Best Overall",
                "context_window": 200000,
                "description": "Recommended default. Elite threat intelligence reasoning and prompt-injection resistance.",
                "is_recommended": True
            },
            {
                "id": "claude-haiku-5-5",
                "name": "Claude Haiku 5.5",
                "category": "Fast & Economical",
                "context_window": 200000,
                "description": "Rapid low-cost classifier for screening high-volume corporate email queues.",
                "is_recommended": True
            },
            {
                "id": "claude-opus-5-5",
                "name": "Claude Opus 5.5",
                "category": "Advanced Reasoning",
                "context_window": 200000,
                "description": "Unrivaled analytical depth for forensic audits and state-sponsored phishing investigations.",
                "is_recommended": True
            },
            {
                "id": "claude-3-5-sonnet-20241022",
                "name": "Claude 3.5 Sonnet (v2)",
                "category": "Best Overall",
                "context_window": 200000,
                "description": "Industry-proven benchmark model with exceptional defensive guidance quality.",
                "is_recommended": False
            },
            {
                "id": "claude-3-5-haiku-20241022",
                "name": "Claude 3.5 Haiku",
                "category": "Fast & Economical",
                "context_window": 200000,
                "description": "High-velocity production scanning with Anthropic safety alignment.",
                "is_recommended": False
            }
        ],
        "base_url": "https://api.anthropic.com/v1",
        "requires_key": True,
        "description": "Anthropic Claude models renowned for safety, nuanced understanding, and zero hallucination."
    },
    "ollama": {
        "name": "Ollama (Local AI)",
        "default_model": "gemma4",
        "models": [
            {
                "id": "gemma4",
                "name": "Gemma 4 (Local)",
                "category": "Best Overall",
                "context_window": 32768,
                "description": "Google open weights architecture optimized for local cyber-defense inference.",
                "is_recommended": True
            },
            {
                "id": "qwen3.5",
                "name": "Qwen 3.5 (Local)",
                "category": "Fast & Economical",
                "context_window": 32768,
                "description": "Compact local footprint running smoothly on consumer GPU/CPU hardware.",
                "is_recommended": True
            },
            {
                "id": "qwen3.8",
                "name": "Qwen 3.8 (Local)",
                "category": "Advanced Reasoning",
                "context_window": 65536,
                "description": "Strong structured instruction follower for offline air-gapped security analysis.",
                "is_recommended": True
            },
            {
                "id": "gpt-oss",
                "name": "GPT-OSS (Local)",
                "category": "Best Overall",
                "context_window": 65536,
                "description": "Open weights transformer for self-hosted enterprise privacy.",
                "is_recommended": False
            },
            {
                "id": "llama3.2",
                "name": "Llama 3.2 (Local)",
                "category": "Fast & Economical",
                "context_window": 131072,
                "description": "Standard edge model widely supported across Ollama runtimes.",
                "is_recommended": False
            },
            {
                "id": "mistral",
                "name": "Mistral 7B (Local)",
                "category": "Advanced Reasoning",
                "context_window": 32768,
                "description": "Resilient instruction following for local classification.",
                "is_recommended": False
            }
        ],
        "base_url": "http://localhost:11434",
        "requires_key": False,
        "description": "Local, completely offline, zero-data-leakage open source LLMs. Operates without an API key."
    },
    "huggingface": {
        "name": "Hugging Face Inference",
        "default_model": "meta-llama/Llama-3.3-70B-Instruct",
        "models": [
            {
                "id": "meta-llama/Llama-3.3-70B-Instruct",
                "name": "Llama 3.3 70B Instruct",
                "category": "Best Overall",
                "context_window": 131072,
                "description": "Flagship open weights model served via Hugging Face serverless router.",
                "is_recommended": True
            },
            {
                "id": "meta-llama/Llama-3.2-3B-Instruct",
                "name": "Llama 3.2 3B Instruct",
                "category": "Fast & Economical",
                "context_window": 131072,
                "description": "Ultra-compact model with fast cold-starts and low token usage.",
                "is_recommended": True
            },
            {
                "id": "Qwen/Qwen2.5-72B-Instruct",
                "name": "Qwen 2.5 72B Instruct",
                "category": "Advanced Reasoning",
                "context_window": 131072,
                "description": "High-grade instruction compliance and detailed explanation synthesis.",
                "is_recommended": True
            },
            {
                "id": "mistralai/Mistral-7B-Instruct-v0.3",
                "name": "Mistral 7B Instruct v0.3",
                "category": "Fast & Economical",
                "context_window": 32768,
                "description": "Established open source model with broad community fine-tunes.",
                "is_recommended": False
            }
        ],
        "base_url": "https://api-inference.huggingface.co/models",
        "requires_key": True,
        "description": "Serverless inference for open weights models through the Hugging Face Router."
    }
}


# ------------------------------------------------------------------------------
# In-Memory Cache for Dynamic Models Discovery (TTL: 300 seconds)
# ------------------------------------------------------------------------------
_MODEL_DISCOVERY_CACHE: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}
CACHE_TTL_SECONDS = 300


# ------------------------------------------------------------------------------
# SSRF Validation Utility
# ------------------------------------------------------------------------------
BLOCKED_HOSTS = {
    "169.254.169.254",          # AWS/GCP metadata
    "metadata.google.internal", # GCP metadata
    "100.100.100.200",          # Alibaba metadata
}

def validate_base_url(url: Optional[str], provider: str) -> Optional[str]:
    """
    Validates custom base URLs to prevent Server-Side Request Forgery (SSRF).
    Allows localhost for Ollama, but forbids internal metadata endpoints.
    """
    if not url or not url.strip():
        return None
    cleaned = url.strip()
    parsed = urllib.parse.urlparse(cleaned)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Invalid URL scheme. Only HTTP and HTTPS are permitted.")

    hostname = (parsed.hostname or "").lower()
    if hostname in BLOCKED_HOSTS:
        raise ValueError("Access to link-local or cloud metadata endpoints is strictly forbidden.")

    # Only Ollama is permitted to use plaintext HTTP on loopback
    if parsed.scheme == "http":
        is_loopback = hostname in ("localhost", "127.0.0.1", "::1")
        if not (provider == "ollama" and is_loopback):
            raise ValueError("Insecure HTTP is only permitted for local Ollama endpoints (localhost / 127.0.0.1).")

    return cleaned


# ------------------------------------------------------------------------------
# Unified LLM Gateway Class
# ------------------------------------------------------------------------------
class LLMGateway:
    def __init__(self):
        self.catalog = PROVIDER_CATALOG

    def get_active_credential(self, db: Session) -> Optional[LLMCredential]:
        """Fetch the currently active saved credential from SQLite."""
        return db.query(LLMCredential).filter(LLMCredential.is_active == True).order_by(LLMCredential.updated_at.desc()).first()

    def get_credential_by_provider(self, db: Session, provider: str) -> Optional[LLMCredential]:
        """Fetch saved credential for a specific provider."""
        return db.query(LLMCredential).filter(LLMCredential.provider == provider.lower().strip()).first()

    # --------------------------------------------------------------------------
    # Dynamic Model Discovery with Caching & Verification
    # --------------------------------------------------------------------------
    def discover_models(
        self,
        provider: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Dynamically queries the provider's official Models API.
        Enriches models with cybersecurity suitability categories, context windows, and recommendations.
        Falls back to the maintained November 2026 catalog when API queries fail or keys are absent.
        """
        prov = provider.lower().strip()
        cat = self.catalog.get(prov)
        if not cat:
            return []

        cache_key = f"{prov}_{base_url or ''}_{api_key[:8] if api_key else 'none'}"
        now = time.time()
        if cache_key in _MODEL_DISCOVERY_CACHE:
            ts, cached_models = _MODEL_DISCOVERY_CACHE[cache_key]
            if now - ts < CACHE_TTL_SECONDS:
                return cached_models

        discovered: List[Dict[str, Any]] = []

        try:
            # 1. Google Gemini
            if prov == "gemini":
                if api_key:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
                    req = urllib.request.Request(url, headers={"User-Agent": "PhishGuard-AI/2.0"})
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        for m in data.get("models", []):
                            methods = m.get("supportedGenerationMethods", [])
                            if "generateContent" in methods:
                                raw_id = m.get("name", "").replace("models/", "")
                                display_name = m.get("displayName", raw_id)
                                ctx = m.get("inputTokenLimit", 1048576)
                                discovered.append({
                                    "id": raw_id,
                                    "name": display_name,
                                    "category": self._categorize_model(raw_id),
                                    "context_window": ctx,
                                    "description": m.get("description", "Google Gemini multimodal intelligence model."),
                                    "is_recommended": raw_id in ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro", "gemini-2.0-flash"]
                                })

            # 2. OpenAI
            elif prov == "openai":
                if api_key:
                    endpoint = f"{(base_url or 'https://api.openai.com/v1').rstrip('/')}/models"
                    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "PhishGuard-AI/2.0"}
                    req = urllib.request.Request(endpoint, headers=headers)
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        for m in data.get("data", []):
                            m_id = m.get("id", "")
                            # Filter for chat completion models
                            if any(m_id.startswith(pfx) for pfx in ["gpt-4", "gpt-3.5", "o1", "o3", "chatgpt"]):
                                if not any(x in m_id for x in ["audio", "realtime", "whisper", "tts", "embedding", "moderation"]):
                                    discovered.append({
                                        "id": m_id,
                                        "name": m_id.upper(),
                                        "category": self._categorize_model(m_id),
                                        "context_window": 128000,
                                        "description": "OpenAI official chat model.",
                                        "is_recommended": m_id in ["gpt-4o", "gpt-4o-mini", "o1-mini", "o1"]
                                    })

            # 3. Groq
            elif prov == "groq":
                if api_key:
                    endpoint = f"{(base_url or 'https://api.groq.com/openai/v1').rstrip('/')}/models"
                    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": "PhishGuard-AI/2.0"}
                    req = urllib.request.Request(endpoint, headers=headers)
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        for m in data.get("data", []):
                            m_id = m.get("id", "")
                            ctx = m.get("context_window", 131072)
                            discovered.append({
                                "id": m_id,
                                "name": m_id,
                                "category": self._categorize_model(m_id),
                                "context_window": ctx,
                                "description": f"Groq LPU accelerated: {m_id}",
                                "is_recommended": any(r in m_id for r in ["gpt-oss", "llama-3.3-70b", "llama-3.1-8b"])
                            })

            # 4. OpenRouter (Public endpoint, works with or without key)
            elif prov == "openrouter":
                endpoint = f"{(base_url or 'https://openrouter.ai/api/v1').rstrip('/')}/models"
                headers = {"User-Agent": "PhishGuard-AI/2.0"}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                req = urllib.request.Request(endpoint, headers=headers)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    for m in data.get("data", [])[:60]:
                        m_id = m.get("id", "")
                        # Text generation models only
                        discovered.append({
                            "id": m_id,
                            "name": m.get("name", m_id),
                            "category": self._categorize_model(m_id),
                            "context_window": m.get("context_length", 128000),
                            "description": m.get("description", "OpenRouter multi-provider model.")[:140],
                            "is_recommended": any(r in m_id for r in ["claude-3.5-sonnet", "deepseek-r1", "deepseek-chat", "llama-3.3-70b"])
                        })

            # 5. Anthropic Claude
            elif prov == "claude":
                if api_key:
                    endpoint = "https://api.anthropic.com/v1/models"
                    headers = {
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "User-Agent": "PhishGuard-AI/2.0"
                    }
                    req = urllib.request.Request(endpoint, headers=headers)
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        for m in data.get("data", []):
                            m_id = m.get("id", "")
                            discovered.append({
                                "id": m_id,
                                "name": m.get("display_name", m_id),
                                "category": self._categorize_model(m_id),
                                "context_window": 200000,
                                "description": "Anthropic Claude safety-aligned reasoning model.",
                                "is_recommended": any(r in m_id for r in ["sonnet", "haiku", "opus"])
                            })

            # 6. Ollama Local (/api/tags)
            elif prov == "ollama":
                host = (base_url or "http://localhost:11434").rstrip("/")
                endpoint = f"{host}/api/tags"
                req = urllib.request.Request(endpoint, headers={"User-Agent": "PhishGuard-AI/2.0"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    for m in data.get("models", []):
                        m_name = m.get("name", "")
                        tag = m_name.split(":")[0]
                        discovered.append({
                            "id": m_name,
                            "name": f"{m_name} (Installed)",
                            "category": self._categorize_model(tag),
                            "context_window": 32768,
                            "description": f"Locally installed Ollama model. Size: {round(m.get('size', 0) / (1024*1024*1024), 2)} GB",
                            "is_recommended": True
                        })

        except Exception as e:
            # Fall back safely to curated list on error
            pass

        # If live discovery found models, prioritize recommended ones and merge with catalog
        if discovered:
            # Deduplicate by ID
            seen = set()
            clean_list = []
            for item in discovered:
                if item["id"] not in seen:
                    seen.add(item["id"])
                    clean_list.append(item)
            # Sort: recommended first, then alphabetically
            clean_list.sort(key=lambda x: (not x.get("is_recommended", False), x["name"]))
            _MODEL_DISCOVERY_CACHE[cache_key] = (now, clean_list)
            return clean_list

        # If live discovery failed or returned empty (e.g. no key yet), return catalog presets
        fallback_models = cat.get("models", [])
        _MODEL_DISCOVERY_CACHE[cache_key] = (now, fallback_models)
        return fallback_models

    def _categorize_model(self, model_id: str) -> str:
        """Helper to classify a model into one of 3 PhishGuard AI cybersecurity tiers."""
        mid = model_id.lower()
        if any(k in mid for k in ["r1", "reasoning", "opus", "o1", "3.1-pro", "70b", "120b"]):
            return "Advanced Reasoning"
        if any(k in mid for k in ["mini", "flash-lite", "instant", "8b", "3b", "haiku", "20b"]):
            return "Fast & Economical"
        return "Best Overall"

    # --------------------------------------------------------------------------
    # Live Connection Testing with Minimal Generation & JSON Verification
    # --------------------------------------------------------------------------
    def test_connection(
        self,
        provider: str,
        model_name: str,
        api_key: Optional[str],
        base_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validates configuration and executes an ACTUAL test generation.
        Verifies non-empty response, measures round-trip latency, and tests JSON parsing capability.
        Never declares a provider as working based solely on key syntax validation.
        """
        start_time = time.time()
        provider = provider.lower().strip()
        cat = self.catalog.get(provider, {})

        if not cat:
            return {"success": False, "error": f"Unsupported provider: {provider}"}

        # Decrypt key if encrypted token passed
        actual_key = decrypt_key(api_key)

        if cat.get("requires_key") and not actual_key:
            return {"success": False, "error": f"API key is required for {cat.get('name', provider)}."}

        # Validate custom base_url
        if base_url:
            try:
                base_url = validate_base_url(base_url, provider)
            except ValueError as ve:
                return {"success": False, "error": str(ve)}

        test_prompt = "Return exactly this JSON object: {\"status\": \"ok\", \"verified\": true, \"engine\": \"PhishGuard AI\"}"
        system_instruction = "You are a cyber security analysis assistant. Output strictly raw JSON only."

        try:
            reply_text = ""
            json_parsed = False

            # 1. Google Gemini
            if provider == "gemini":
                import google.generativeai as genai
                genai.configure(api_key=actual_key)
                m = genai.GenerativeModel(model_name or cat.get("default_model"))
                resp = m.generate_content(test_prompt)
                reply_text = resp.text.strip() if resp and resp.text else ""

            # 2. OpenAI-compatible providers: OpenAI, Groq, OpenRouter
            elif provider in ["openai", "groq", "openrouter"]:
                api_base = (base_url or cat.get("base_url") or "https://api.openai.com/v1").rstrip("/")
                endpoint = f"{api_base}/chat/completions"

                payload = {
                    "model": model_name or cat.get("default_model"),
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": test_prompt}
                    ],
                    "temperature": 0.1,
                    "max_tokens": 100
                }
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {actual_key}",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                if provider == "openrouter":
                    headers["HTTP-Referer"] = "http://localhost:5173"
                    headers["X-Title"] = "PhishGuard AI"

                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=12) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    reply_text = data["choices"][0]["message"]["content"].strip()

            # 3. Anthropic Claude
            elif provider == "claude":
                endpoint = "https://api.anthropic.com/v1/messages"
                payload = {
                    "model": model_name or cat.get("default_model"),
                    "max_tokens": 100,
                    "system": system_instruction,
                    "messages": [{"role": "user", "content": test_prompt}]
                }
                headers = {
                    "Content-Type": "application/json",
                    "x-api-key": actual_key,
                    "anthropic-version": "2023-06-01",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=12) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    reply_text = data["content"][0]["text"].strip()

            # 4. Ollama (Local)
            elif provider == "ollama":
                host = (base_url or "http://localhost:11434").rstrip("/")
                endpoint = f"{host}/api/generate"
                payload = {
                    "model": model_name or cat.get("default_model"),
                    "prompt": test_prompt,
                    "system": system_instruction,
                    "stream": False,
                    "format": "json"
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=10) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    reply_text = data.get("response", "").strip()

            # 5. Hugging Face Inference
            elif provider == "huggingface":
                m_target = model_name or cat.get("default_model")
                endpoint = f"https://api-inference.huggingface.co/models/{m_target}"
                payload = {"inputs": test_prompt, "parameters": {"max_new_tokens": 100}}
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {actual_key}",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=14) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    if isinstance(data, list) and len(data) > 0:
                        reply_text = str(data[0].get("generated_text", "")).strip()
                    else:
                        reply_text = str(data).strip()

            latency_ms = round((time.time() - start_time) * 1000)

            if not reply_text:
                return {
                    "success": False,
                    "provider": provider,
                    "model": model_name,
                    "latency_ms": latency_ms,
                    "error": "Provider connected but returned an empty response."
                }

            # Attempt JSON structure check
            try:
                cleaned = re.sub(r"^```(?:json)?\s*", "", reply_text.strip())
                cleaned = re.sub(r"\s*```$", "", cleaned)
                json_match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
                if json_match:
                    json.loads(json_match.group(1))
                    json_parsed = True
            except Exception:
                pass

            return {
                "success": True,
                "provider": provider,
                "model": model_name,
                "latency_ms": latency_ms,
                "response": reply_text[:300],
                "json_supported": json_parsed
            }

        except urllib.error.HTTPError as e:
            latency_ms = round((time.time() - start_time) * 1000)
            err_body = e.read().decode("utf-8", errors="ignore")
            # Sanitize error message to prevent accidental key leakage
            sanitized_err = re.sub(r"(AIzaSy[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9_-]{20,}|gsk_[A-Za-z0-9_-]{20,})", "REDACTED", err_body)
            return {
                "success": False,
                "provider": provider,
                "model": model_name,
                "latency_ms": latency_ms,
                "error": f"HTTP {e.code}: {sanitized_err[:250]}"
            }
        except Exception as ex:
            latency_ms = round((time.time() - start_time) * 1000)
            sanitized_msg = re.sub(r"(AIzaSy[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9_-]{20,}|gsk_[A-Za-z0-9_-]{20,})", "REDACTED", str(ex))
            return {
                "success": False,
                "provider": provider,
                "model": model_name,
                "latency_ms": latency_ms,
                "error": f"Connection failed: {sanitized_msg[:250]}"
            }

    # --------------------------------------------------------------------------
    # Production Multi-Turn Inference Execution
    # --------------------------------------------------------------------------
    def generate_chat(
        self,
        db: Session,
        messages: List[Dict[str, str]],
        system_prompt: str = "",
        max_tokens: int = 1500
    ) -> Optional[str]:
        """
        Executes live inference using whichever LLM credential is currently active in SQLite.
        Seamlessly decrypts keys in memory without ever writing them to logs or responses.
        Falls back across environment variables and deterministic rule engines.
        """
        cred = self.get_active_credential(db)
        
        # Check if active credential exists and is usable
        usable = bool(cred and (cred.decrypted_key or cred.provider == "ollama"))

        if not usable:
            # Fall back to environment keys if set
            if settings.GEMINI_API_KEY:
                cred = LLMCredential(provider="gemini", model_name="gemini-2.0-flash", encrypted_api_key=encrypt_key(settings.GEMINI_API_KEY))
            elif settings.OPENAI_API_KEY:
                cred = LLMCredential(provider="openai", model_name="gpt-4o-mini", encrypted_api_key=encrypt_key(settings.OPENAI_API_KEY))
            else:
                return None

        provider = cred.provider.lower()
        model_name = cred.model_name
        api_key = cred.decrypted_key

        try:
            # 1. Google Gemini
            if provider == "gemini":
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                m = genai.GenerativeModel(
                    model_name or "gemini-2.0-flash",
                    system_instruction=system_prompt if system_prompt else None
                )
                history_text = "\n".join([f"{m_item['role'].upper()}: {m_item['content']}" for m_item in messages])
                resp = m.generate_content(history_text)
                return resp.text.strip() if resp and resp.text else None

            # 2. OpenAI-compatible: OpenAI, Groq, OpenRouter
            elif provider in ["groq", "openrouter", "openai"]:
                api_base = (cred.base_url or self.catalog.get(provider, {}).get("base_url") or "https://api.openai.com/v1").rstrip("/")
                endpoint = f"{api_base}/chat/completions"

                api_msgs = []
                if system_prompt:
                    api_msgs.append({"role": "system", "content": system_prompt})
                api_msgs.extend(messages)

                payload = {
                    "model": model_name,
                    "messages": api_msgs,
                    "temperature": 0.3,
                    "max_tokens": max_tokens
                }
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                if provider == "openrouter":
                    headers["HTTP-Referer"] = "http://localhost:5173"
                    headers["X-Title"] = "PhishGuard AI"

                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=18) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    return data["choices"][0]["message"]["content"].strip()

            # 3. Ollama (Local)
            elif provider == "ollama":
                host = (cred.base_url or "http://localhost:11434").rstrip("/")
                endpoint = f"{host}/api/chat"
                api_msgs = []
                if system_prompt:
                    api_msgs.append({"role": "system", "content": system_prompt})
                api_msgs.extend(messages)
                payload = {
                    "model": model_name,
                    "messages": api_msgs,
                    "stream": False
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    return data["message"]["content"].strip()

            # 4. Anthropic Claude
            elif provider == "claude":
                endpoint = "https://api.anthropic.com/v1/messages"
                payload = {
                    "model": model_name or "claude-sonnet-5-5",
                    "max_tokens": max_tokens,
                    "messages": [{"role": "user", "content": "\n".join([f"{m_item['role'].upper()}: {m_item['content']}" for m_item in messages])}]
                }
                if system_prompt:
                    payload["system"] = system_prompt
                headers = {
                    "Content-Type": "application/json",
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    return data["content"][0]["text"].strip()

            # 5. Hugging Face Inference
            elif provider == "huggingface":
                m_target = model_name or "meta-llama/Llama-3.3-70B-Instruct"
                endpoint = f"https://api-inference.huggingface.co/models/{m_target}"
                full_prompt = f"{system_prompt}\n\n" if system_prompt else ""
                full_prompt += "\n".join([f"{m_item['role'].upper()}: {m_item['content']}" for m_item in messages])
                payload = {"inputs": full_prompt, "parameters": {"max_new_tokens": max_tokens}}
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                    "User-Agent": "PhishGuard-AI/2.0"
                }
                req = urllib.request.Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    if isinstance(data, list) and len(data) > 0:
                        return str(data[0].get("generated_text", "")).strip()
                    return str(data).strip()

        except Exception as e:
            # Never expose keys in error logs
            clean_err = re.sub(r"(AIzaSy[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9_-]{20,}|gsk_[A-Za-z0-9_-]{20,})", "REDACTED", str(e))
            print(f"LLM Gateway Error calling {provider}: {clean_err}")
            return None

        return None

    def generate(
        self,
        db: Session,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int = 800,
        temperature: float = 0.3
    ) -> Optional[str]:
        """Single prompt generation interface with transparent multi-provider execution."""
        messages = [{"role": "user", "content": prompt}]
        res = self.generate_chat(db, messages, system_prompt=system_prompt, max_tokens=max_tokens)
        if res:
            return res

        # Fallback to secondary configured credentials if primary fails
        try:
            other_creds = db.query(LLMCredential).filter(
                LLMCredential.is_active == False,
                (LLMCredential.encrypted_api_key.isnot(None) | (LLMCredential.provider == "ollama"))
            ).all()
            for alt in other_creds:
                alt_key = alt.decrypted_key
                if alt.provider == "gemini" and alt_key:
                    import google.generativeai as genai
                    genai.configure(api_key=alt_key)
                    m = genai.GenerativeModel(alt.model_name or "gemini-2.0-flash")
                    resp = m.generate_content(prompt)
                    if resp and resp.text:
                        return resp.text.strip()
        except Exception:
            pass

        return None

    def generate_structured(
        self,
        db: Session,
        prompt: str,
        system_prompt: str = "",
        schema_hint: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Generate structured JSON from the active LLM with robust extraction and repair.
        Guarantees that raw LLM output is parsed, sanitized, and safely usable by application logic.
        """
        sys = system_prompt or ""
        if schema_hint:
            sys += f"\n\nYou MUST respond strictly in valid JSON format conforming to:\n{schema_hint}"
        else:
            sys += "\n\nYou MUST format your entire response as a valid JSON object. Do not include markdown code fence formatting or commentary outside the JSON."

        raw = self.generate(db, prompt, system_prompt=sys)
        if not raw:
            return None

        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)

        match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
        if match:
            json_str = match.group(1)
            try:
                parsed = json.loads(json_str)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                try:
                    repaired = re.sub(r",\s*([\]}])", r"\1", json_str)
                    return json.loads(repaired)
                except Exception:
                    pass

        return None

    def get_active_provider_summary(self, db: Session) -> Dict[str, Any]:
        """Provides a safe overview of the currently active AI engine."""
        cred = self.get_active_credential(db)
        if cred:
            return {
                "provider": cred.provider,
                "model": cred.model_name,
                "is_configured": bool(cred.decrypted_key or cred.provider == "ollama"),
                "connection_status": cred.connection_status or "untested",
                "latency_ms": cred.latency_ms,
                "last_tested_at": cred.last_tested_at.isoformat() if cred.last_tested_at else None
            }
        return {
            "provider": "offline_deterministic",
            "model": "Context-Grounded-Pipeline-v2",
            "is_configured": False,
            "connection_status": "active",
            "latency_ms": 0,
            "last_tested_at": None
        }

llm_gateway = LLMGateway()
llm_service = llm_gateway
LLMService = LLMGateway
