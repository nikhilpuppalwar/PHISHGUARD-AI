from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class AttackTypeOut(BaseModel):
    attack_type_id: str
    name: str
    description: str
    sample_indicators: List[str]
    mitigation_tips: List[str]

    class Config:
        from_attributes = True

class DatasetOut(BaseModel):
    dataset_id: str
    name: str
    path_or_source: str
    row_count: int
    positive_count: int
    negative_count: int
    role: str
    version: str
    added_at: datetime

    class Config:
        from_attributes = True

class ModelVersionOut(BaseModel):
    model_id: str
    agent_type: str
    algorithm: str
    dataset_ids: List[str]
    metrics: Dict[str, Any]
    trained_at: datetime
    is_active: bool

    class Config:
        from_attributes = True

class AnalyticsSummaryOut(BaseModel):
    total_submissions: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    average_risk_score: float
    channel_breakdown: Dict[str, int]
    attack_type_breakdown: Dict[str, int]
    timeline: List[Dict[str, Any]]

class LLMModelItem(BaseModel):
    id: str
    name: str
    category: str = "Best Overall"  # "Best Overall", "Fast & Economical", "Advanced Reasoning"
    context_window: Optional[int] = None
    description: Optional[str] = None
    is_recommended: bool = False

class LLMProviderInfo(BaseModel):
    id: str
    name: str
    default_model: str
    models: List[str]
    model_items: Optional[List[LLMModelItem]] = None
    requires_key: bool
    base_url: Optional[str] = None
    description: str

class LLMCredentialCreate(BaseModel):
    provider: str
    model_name: str
    api_key: Optional[str] = ""
    base_url: Optional[str] = None
    is_active: Optional[bool] = False

class LLMCredentialOut(BaseModel):
    credential_id: str
    provider: str
    model_name: str
    masked_key: str
    is_configured: bool = False
    base_url: Optional[str] = None
    is_active: bool
    connection_status: Optional[str] = "untested"
    last_tested_at: Optional[datetime] = None
    latency_ms: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class LLMTestRequest(BaseModel):
    provider: str
    model_name: str
    api_key: Optional[str] = ""
    base_url: Optional[str] = None

class LLMTestResponse(BaseModel):
    success: bool
    provider: str
    model: str
    latency_ms: Optional[int] = None
    response: Optional[str] = None
    json_supported: Optional[bool] = False
    error: Optional[str] = None

class LLMDiscoverRequest(BaseModel):
    provider: str
    api_key: Optional[str] = ""
    base_url: Optional[str] = None

class LLMDiscoverResponse(BaseModel):
    provider: str
    models: List[LLMModelItem]
    count: int
    cached: bool = False

