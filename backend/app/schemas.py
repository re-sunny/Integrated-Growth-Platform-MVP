from typing import Literal

from pydantic import BaseModel, Field


class Campaign(BaseModel):
    id: str
    name: str
    channel: Literal["search", "display", "commerce", "crm"]
    status: Literal["active", "paused", "draft"] = "active"
    goal: Literal["growth", "profit", "retention", "awareness"] = "growth"
    budget: float
    roas: float
    ctr: float
    margin: float
    audience_fit: float = Field(ge=0, le=1)


class RecommendationItem(BaseModel):
    id: str
    title: str
    category: str
    relevance: float
    margin: float
    inventory: Literal["high", "medium", "low"]


class SearchDocument(BaseModel):
    id: str
    title: str
    description: str
    keywords: list[str]
    score: float


class SearchDocumentCreate(BaseModel):
    title: str
    description: str
    keywords: list[str]
    score: float = Field(ge=0)


class SearchDocumentUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    keywords: list[str] | None = None
    score: float | None = Field(default=None, ge=0)


class DecisionRequest(BaseModel):
    campaign_id: str
    user_intent: Literal["discover", "compare", "buy", "retain"]
    inventory_pressure: float = Field(ge=0, le=1)
    profitability_weight: float = Field(ge=0, le=1)


class DecisionResponse(BaseModel):
    campaign_id: str
    recommended_action: str
    confidence: float
    expected_roas_lift: float
    expected_profit_lift: float
    rationale: list[str]


class CampaignCreate(BaseModel):
    name: str
    channel: Literal["search", "display", "commerce", "crm"]
    status: Literal["active", "paused", "draft"] = "draft"
    goal: Literal["growth", "profit", "retention", "awareness"] = "growth"
    budget: float = Field(gt=0)
    roas: float = Field(gt=0)
    ctr: float = Field(gt=0)
    margin: float = Field(ge=0, le=1)
    audience_fit: float = Field(ge=0, le=1)


class CampaignUpdate(BaseModel):
    name: str | None = None
    channel: Literal["search", "display", "commerce", "crm"] | None = None
    status: Literal["active", "paused", "draft"] | None = None
    goal: Literal["growth", "profit", "retention", "awareness"] | None = None
    budget: float | None = Field(default=None, gt=0)
    roas: float | None = Field(default=None, gt=0)
    ctr: float | None = Field(default=None, gt=0)
    margin: float | None = Field(default=None, ge=0, le=1)
    audience_fit: float | None = Field(default=None, ge=0, le=1)


class Alert(BaseModel):
    id: str
    title: str
    severity: Literal["critical", "warning", "info"]
    summary: str
    metric: str
    campaign_id: str | None = None


class Suggestion(BaseModel):
    id: str
    title: str
    summary: str
    impact: Literal["high", "medium", "low"]
    campaign_id: str | None = None


class RecommendationPolicy(BaseModel):
    id: str = "default-policy"
    prioritize_margin: bool = True
    prioritize_relevance: bool = True
    prioritize_inventory: bool = True
    inventory_boost: float = Field(ge=0, le=2, default=0.2)
    margin_weight: float = Field(ge=0, le=1, default=0.3)
    relevance_weight: float = Field(ge=0, le=1, default=0.7)


class RecommendationPolicyUpdate(BaseModel):
    prioritize_margin: bool
    prioritize_relevance: bool
    prioritize_inventory: bool
    inventory_boost: float = Field(ge=0, le=2)
    margin_weight: float = Field(ge=0, le=1)
    relevance_weight: float = Field(ge=0, le=1)


class OperationLog(BaseModel):
    id: str
    action: str
    entity: str
    entity_id: str
    summary: str
    created_at: str


class UploadResult(BaseModel):
    entity: Literal["campaigns", "search_documents"]
    inserted: int
    skipped: int


class SimulationRequest(BaseModel):
    campaign_id: str
    budget_delta_pct: float = Field(ge=-100, le=300)
    margin_delta_pct: float = Field(ge=-50, le=50)
    audience_fit_delta_pct: float = Field(ge=-50, le=50)
    strategy: Literal["balanced", "growth", "profit", "retention"] = "balanced"


class SimulationResponse(BaseModel):
    campaign_id: str
    original_budget: float
    projected_budget: float
    projected_roas: float
    projected_margin: float
    projected_confidence: float
    summary: str
