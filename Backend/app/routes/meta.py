from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.meta import AttackType, Dataset, ModelVersion
from app.schemas.meta import AttackTypeOut, DatasetOut, ModelVersionOut

router = APIRouter(tags=["Metadata & System Information"])

@router.get("/attack-types", response_model=List[AttackTypeOut])
def get_attack_types(db: Session = Depends(get_db)):
    """
    FR-18: Attack Type Glossary lookup table.
    """
    return db.query(AttackType).all()

@router.get("/datasets", response_model=List[DatasetOut])
def get_datasets(db: Session = Depends(get_db)):
    """
    Returns inventory of audited training datasets per TRD §6.
    """
    return db.query(Dataset).all()

@router.get("/models", response_model=List[ModelVersionOut])
def get_models(db: Session = Depends(get_db)):
    """
    Returns registered multi-agent ML models with verified evaluation metrics.
    """
    return db.query(ModelVersion).filter(ModelVersion.is_active == True).all()

from datetime import datetime
from pydantic import BaseModel
from fastapi import HTTPException
from app.models.meta import LLMCredential
from app.schemas.meta import (
    LLMProviderInfo, LLMModelItem, LLMCredentialCreate, LLMCredentialOut,
    LLMTestRequest, LLMTestResponse, LLMDiscoverRequest, LLMDiscoverResponse
)
from app.services.llm_gateway import llm_gateway, PROVIDER_CATALOG, validate_base_url
from app.services.crypto_service import encrypt_key, decrypt_key, mask_key

@router.get("/llm/providers", response_model=List[LLMProviderInfo])
def get_llm_providers():
    """
    Returns the catalog of supported multi-model LLM providers:
    Google Gemini, OpenAI, Groq, OpenRouter, Claude, Ollama, Hugging Face.
    Provides November 2026 default models and rich categorization.
    """
    res = []
    for pid, pdata in PROVIDER_CATALOG.items():
        model_items = [
            LLMModelItem(
                id=m["id"],
                name=m["name"],
                category=m.get("category", "Best Overall"),
                context_window=m.get("context_window"),
                description=m.get("description"),
                is_recommended=m.get("is_recommended", False)
            ) for m in pdata["models"]
        ]
        res.append(LLMProviderInfo(
            id=pid,
            name=pdata["name"],
            default_model=pdata["default_model"],
            models=[m["id"] for m in pdata["models"]],
            model_items=model_items,
            requires_key=pdata["requires_key"],
            base_url=pdata.get("base_url"),
            description=pdata["description"]
        ))
    return res

@router.get("/llm/credentials", response_model=List[LLMCredentialOut])
def get_llm_credentials(db: Session = Depends(get_db)):
    """
    Fetch all LLM credentials saved in the database.
    Security guarantee: Stored API keys are ALWAYS masked. Raw secret keys are never returned.
    """
    creds = db.query(LLMCredential).order_by(LLMCredential.updated_at.desc()).all()
    out = []
    for c in creds:
        # Determine configuration status
        is_cfg = bool(c.decrypted_key or c.provider == "ollama")
        out.append(LLMCredentialOut(
            credential_id=c.credential_id,
            provider=c.provider,
            model_name=c.model_name,
            masked_key=mask_key(c.encrypted_api_key or c.api_key),
            is_configured=is_cfg,
            base_url=c.base_url,
            is_active=c.is_active,
            connection_status=c.connection_status or "untested",
            last_tested_at=c.last_tested_at,
            latency_ms=c.latency_ms,
            created_at=c.created_at,
            updated_at=c.updated_at
        ))
    return out

@router.post("/llm/credentials", response_model=LLMCredentialOut)
def save_llm_credential(cred_in: LLMCredentialCreate, db: Session = Depends(get_db)):
    """
    Save or update an LLM provider credential in SQLite.
    Security guarantees:
      - API keys are encrypted with AES/Fernet before storage.
      - Never overwrites an existing API key with an empty value.
      - Never exposes plaintext keys in responses.
      - Protects against SSRF on custom base URLs.
    """
    provider = cred_in.provider.lower().strip()
    if provider not in PROVIDER_CATALOG:
        raise HTTPException(status_code=400, detail=f"Unsupported LLM provider: {provider}")

    # Validate custom base_url for SSRF
    clean_base_url = None
    if cred_in.base_url:
        try:
            clean_base_url = validate_base_url(cred_in.base_url, provider)
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))

    # Check if credential for this provider already exists
    existing = db.query(LLMCredential).filter(LLMCredential.provider == provider).first()

    if cred_in.is_active:
        # Deactivate any currently active credentials
        db.query(LLMCredential).update({LLMCredential.is_active: False})

    new_encrypted = encrypt_key(cred_in.api_key) if cred_in.api_key and cred_in.api_key.strip() else None

    if existing:
        existing.model_name = cred_in.model_name.strip()
        # Never overwrite an existing key with empty string / None
        if new_encrypted:
            existing.encrypted_api_key = new_encrypted
            existing.api_key = None  # Clear legacy plaintext column
        if clean_base_url is not None:
            existing.base_url = clean_base_url
        if cred_in.is_active is not None:
            existing.is_active = cred_in.is_active
        existing.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        target = existing
    else:
        target = LLMCredential(
            provider=provider,
            model_name=cred_in.model_name.strip(),
            encrypted_api_key=new_encrypted,
            api_key=None,
            base_url=clean_base_url,
            is_active=cred_in.is_active if cred_in.is_active is not None else False,
            connection_status="untested"
        )
        db.add(target)
        db.commit()
        db.refresh(target)

    # Sync with runtime environment if Gemini or OpenAI
    decrypted = target.decrypted_key
    if provider == "gemini" and decrypted:
        import os
        from app.config import settings
        settings.GEMINI_API_KEY = decrypted
        os.environ["GEMINI_API_KEY"] = decrypted
        try:
            import google.generativeai as genai
            genai.configure(api_key=decrypted)
        except Exception:
            pass
    elif provider == "openai" and decrypted:
        import os
        from app.config import settings
        settings.OPENAI_API_KEY = decrypted
        os.environ["OPENAI_API_KEY"] = decrypted

    return LLMCredentialOut(
        credential_id=target.credential_id,
        provider=target.provider,
        model_name=target.model_name,
        masked_key=mask_key(target.encrypted_api_key or target.api_key),
        is_configured=bool(target.decrypted_key or target.provider == "ollama"),
        base_url=target.base_url,
        is_active=target.is_active,
        connection_status=target.connection_status or "untested",
        last_tested_at=target.last_tested_at,
        latency_ms=target.latency_ms,
        created_at=target.created_at,
        updated_at=target.updated_at
    )

@router.put("/llm/credentials/{credential_id}/activate", response_model=LLMCredentialOut)
def activate_llm_credential(credential_id: str, db: Session = Depends(get_db)):
    """
    Set specified LLM credential as the active model in the database.
    Applies immediately to future threat analyses without backend restarts.
    """
    target = db.query(LLMCredential).filter(LLMCredential.credential_id == credential_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="LLM Credential not found")

    db.query(LLMCredential).update({LLMCredential.is_active: False})
    target.is_active = True
    target.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(target)

    # Sync runtime environment if applicable
    decrypted = target.decrypted_key
    if target.provider == "gemini" and decrypted:
        import os
        from app.config import settings
        settings.GEMINI_API_KEY = decrypted
        os.environ["GEMINI_API_KEY"] = decrypted
    elif target.provider == "openai" and decrypted:
        import os
        from app.config import settings
        settings.OPENAI_API_KEY = decrypted
        os.environ["OPENAI_API_KEY"] = decrypted

    return LLMCredentialOut(
        credential_id=target.credential_id,
        provider=target.provider,
        model_name=target.model_name,
        masked_key=mask_key(target.encrypted_api_key or target.api_key),
        is_configured=bool(target.decrypted_key or target.provider == "ollama"),
        base_url=target.base_url,
        is_active=target.is_active,
        connection_status=target.connection_status or "untested",
        last_tested_at=target.last_tested_at,
        latency_ms=target.latency_ms,
        created_at=target.created_at,
        updated_at=target.updated_at
    )

@router.delete("/llm/credentials/{credential_id}")
def delete_llm_credential(credential_id: str, db: Session = Depends(get_db)):
    """
    Remove an LLM credential securely from the database.
    """
    target = db.query(LLMCredential).filter(LLMCredential.credential_id == credential_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="LLM Credential not found")
    db.delete(target)
    db.commit()
    return {"status": "deleted", "credential_id": credential_id}

@router.post("/llm/models/discover", response_model=LLMDiscoverResponse)
def discover_llm_models(req: LLMDiscoverRequest, db: Session = Depends(get_db)):
    """
    Dynamically discover currently accessible models from the provider's official API.
    Uses in-memory caching and maps cybersecurity recommendations.
    """
    provider = req.provider.lower().strip()
    api_key = req.api_key
    base_url = req.base_url

    # If api_key not provided in request body, retrieve saved decrypted key from DB
    if not api_key or not api_key.strip():
        saved = db.query(LLMCredential).filter(LLMCredential.provider == provider).first()
        if saved and saved.decrypted_key:
            api_key = saved.decrypted_key
        if not base_url and saved and saved.base_url:
            base_url = saved.base_url

    models_data = llm_gateway.discover_models(
        provider=provider,
        api_key=api_key,
        base_url=base_url
    )

    items = [
        LLMModelItem(
            id=m["id"],
            name=m["name"],
            category=m.get("category", "Best Overall"),
            context_window=m.get("context_window"),
            description=m.get("description"),
            is_recommended=m.get("is_recommended", False)
        ) for m in models_data
    ]

    return LLMDiscoverResponse(
        provider=provider,
        models=items,
        count=len(items),
        cached=False
    )

@router.post("/llm/test", response_model=LLMTestResponse)
def test_llm_connection(req: LLMTestRequest, db: Session = Depends(get_db)):
    """
    Test live connectivity and measure latency to the selected LLM provider and model.
    Executes an actual minimal generation and tests JSON parsing capability.
    Updates the database with connection status and round-trip latency.
    """
    api_key = req.api_key
    base_url = req.base_url
    provider = req.provider.lower().strip()

    saved = db.query(LLMCredential).filter(LLMCredential.provider == provider).first()
    if not api_key or not api_key.strip():
        if saved and saved.decrypted_key:
            api_key = saved.decrypted_key
        if not base_url and saved and saved.base_url:
            base_url = saved.base_url

    result = llm_gateway.test_connection(
        provider=provider,
        model_name=req.model_name,
        api_key=api_key,
        base_url=base_url
    )

    # Persist connection test status to DB if credential exists
    if saved:
        saved.connection_status = "connected" if result.get("success") else "failed"
        saved.last_tested_at = datetime.utcnow()
        if result.get("latency_ms") is not None:
            saved.latency_ms = result.get("latency_ms")
        db.commit()

    return LLMTestResponse(
        success=result.get("success", False),
        provider=req.provider,
        model=req.model_name,
        latency_ms=result.get("latency_ms"),
        response=result.get("response"),
        json_supported=result.get("json_supported", False),
        error=result.get("error")
    )

@router.get("/settings/llm")
def get_llm_status(db: Session = Depends(get_db)):
    active_cred = db.query(LLMCredential).filter(LLMCredential.is_active == True).first()
    return {
        "active_provider": active_cred.provider if active_cred else "offline_deterministic",
        "model_name": active_cred.model_name if active_cred else "Context-Grounded-Pipeline-v2",
        "has_active_key": bool(active_cred and (active_cred.decrypted_key or active_cred.provider == "ollama")),
        "connection_status": active_cred.connection_status if active_cred else "active",
        "latency_ms": active_cred.latency_ms if active_cred else 0,
        "last_tested_at": active_cred.last_tested_at.isoformat() if active_cred and active_cred.last_tested_at else None
    }


