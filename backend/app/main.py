from fastapi import FastAPI, File, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from fastapi import HTTPException

from .schemas import (
    CampaignCreate,
    CampaignUpdate,
    DecisionRequest,
    RecommendationPolicyUpdate,
    SearchDocumentCreate,
    SearchDocumentUpdate,
    SimulationRequest,
)
from .repository import list_campaigns
from .services import (
    create_campaign_record,
    create_search_document_record,
    delete_search_document_record,
    decide_action,
    get_overview,
    get_alerts,
    get_logs,
    get_policy,
    get_suggestions,
    list_model_spec,
    list_search_documents_full,
    recommend_items,
    run_simulation,
    save_policy,
    search_documents,
    update_search_document_record,
    update_campaign_record,
    upload_campaigns_file,
    upload_search_file,
)


app = FastAPI(
    title="Hybrid Advertising Platform",
    version="0.1.0",
    description="Integrated advertising, recommendation, and search decision platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/overview")
def overview() -> dict:
    return get_overview()


@app.get("/api/campaigns")
def campaigns() -> list[dict]:
    return [item.model_dump() for item in list_campaigns()]


@app.post("/api/campaigns")
def create_campaign(payload: CampaignCreate) -> dict:
    return create_campaign_record(payload)


@app.patch("/api/campaigns/{campaign_id}")
def update_campaign(campaign_id: str, payload: CampaignUpdate) -> dict:
    campaign = update_campaign_record(campaign_id, payload)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.get("/api/recommendations")
def recommendations(limit: int = Query(default=3, ge=1, le=10)) -> list[dict]:
    return recommend_items(limit=limit)


@app.get("/api/search")
def search(query: str = Query(default="")) -> list[dict]:
    return search_documents(query)


@app.get("/api/search-documents")
def search_documents_full() -> list[dict]:
    return list_search_documents_full()


@app.post("/api/search-documents")
def create_search_document(payload: SearchDocumentCreate) -> dict:
    return create_search_document_record(payload)


@app.patch("/api/search-documents/{document_id}")
def update_search_document(document_id: str, payload: SearchDocumentUpdate) -> dict:
    document = update_search_document_record(document_id, payload)
    if document is None:
        raise HTTPException(status_code=404, detail="Search document not found")
    return document


@app.delete("/api/search-documents/{document_id}")
def delete_search_document(document_id: str) -> dict:
    deleted = delete_search_document_record(document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Search document not found")
    return {"deleted": True}


@app.post("/api/decisions")
def decisions(payload: DecisionRequest) -> dict:
    return decide_action(payload).model_dump()


@app.get("/api/model")
def model() -> dict:
    return list_model_spec()


@app.get("/api/alerts")
def alerts() -> list[dict]:
    return get_alerts()


@app.get("/api/suggestions")
def suggestions() -> list[dict]:
    return get_suggestions()


@app.post("/api/simulations")
def simulations(payload: SimulationRequest) -> dict:
    result = run_simulation(payload)
    if result is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return result


@app.get("/api/recommendation-policy")
def recommendation_policy() -> dict:
    return get_policy()


@app.put("/api/recommendation-policy")
def recommendation_policy_update(payload: RecommendationPolicyUpdate) -> dict:
    return save_policy(payload)


@app.get("/api/logs")
def logs() -> list[dict]:
    return get_logs()


@app.post("/api/uploads/campaigns")
async def upload_campaigns(file: UploadFile = File(...)) -> dict:
    content = await file.read()
    return upload_campaigns_file(content, file.filename or "")


@app.post("/api/uploads/search-documents")
async def upload_search_documents(file: UploadFile = File(...)) -> dict:
    content = await file.read()
    return upload_search_file(content, file.filename or "")
