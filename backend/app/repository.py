import logging
from datetime import datetime, timezone
import uuid

from .data import CAMPAIGNS, RECOMMENDATIONS, SEARCH_INDEX
from .schemas import (
    Campaign,
    CampaignCreate,
    CampaignUpdate,
    OperationLog,
    RecommendationItem,
    RecommendationPolicy,
    SearchDocument,
    SearchDocumentCreate,
    SearchDocumentUpdate,
)
from .supabase_client import get_supabase

logger = logging.getLogger(__name__)
LOCAL_CAMPAIGNS = {item.id: item for item in CAMPAIGNS}
LOCAL_SEARCH_DOCUMENTS = {item.id: item for item in SEARCH_INDEX}
LOCAL_POLICY = RecommendationPolicy()
LOCAL_LOGS: list[OperationLog] = []


def _rows_to_models(rows: list[dict], model_cls):
    return [model_cls(**row) for row in rows]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def append_log(action: str, entity: str, entity_id: str, summary: str) -> OperationLog:
    log = OperationLog(
        id=f"log-{uuid.uuid4().hex[:10]}",
        action=action,
        entity=entity,
        entity_id=entity_id,
        summary=summary,
        created_at=_now_iso(),
    )
    LOCAL_LOGS.insert(0, log)
    LOCAL_LOGS[:] = LOCAL_LOGS[:100]

    client = get_supabase()
    if client is not None:
        try:
            client.table("operation_logs").insert(log.model_dump()).execute()
        except Exception as exc:
            logger.warning("Supabase log insert failed, using fallback data: %s", exc)
    return log


def list_campaigns() -> list[Campaign]:
    client = get_supabase()
    if client is None:
        return list(LOCAL_CAMPAIGNS.values())

    try:
        response = client.table("campaigns").select("*").execute()
        return _rows_to_models(response.data or [], Campaign)
    except Exception as exc:
        logger.warning("Supabase campaigns fetch failed, using fallback data: %s", exc)
        return list(LOCAL_CAMPAIGNS.values())


def get_campaign(campaign_id: str) -> Campaign | None:
    client = get_supabase()
    if client is None:
        return LOCAL_CAMPAIGNS.get(campaign_id)

    try:
        response = client.table("campaigns").select("*").eq("id", campaign_id).limit(1).execute()
        rows = response.data or []
        return Campaign(**rows[0]) if rows else None
    except Exception as exc:
        logger.warning("Supabase campaign fetch failed, using fallback data: %s", exc)
        return LOCAL_CAMPAIGNS.get(campaign_id)


def create_campaign(payload: CampaignCreate) -> Campaign:
    campaign = Campaign(id=f"cmp-{uuid.uuid4().hex[:10]}", **payload.model_dump())
    client = get_supabase()
    if client is None:
        LOCAL_CAMPAIGNS[campaign.id] = campaign
        append_log("create", "campaign", campaign.id, f"{campaign.name} 캠페인을 생성했습니다.")
        return campaign

    try:
        client.table("campaigns").insert(campaign.model_dump()).execute()
        append_log("create", "campaign", campaign.id, f"{campaign.name} 캠페인을 생성했습니다.")
        return campaign
    except Exception as exc:
        logger.warning("Supabase campaign create failed, using fallback data: %s", exc)
        LOCAL_CAMPAIGNS[campaign.id] = campaign
        append_log("create", "campaign", campaign.id, f"{campaign.name} 캠페인을 생성했습니다.")
        return campaign


def update_campaign(campaign_id: str, payload: CampaignUpdate) -> Campaign | None:
    current = get_campaign(campaign_id)
    if current is None:
        return None

    updated = current.model_copy(update=payload.model_dump(exclude_none=True))
    client = get_supabase()
    if client is None:
        LOCAL_CAMPAIGNS[campaign_id] = updated
        append_log("update", "campaign", campaign_id, f"{updated.name} 캠페인을 수정했습니다.")
        return updated

    try:
        client.table("campaigns").update(payload.model_dump(exclude_none=True)).eq("id", campaign_id).execute()
        append_log("update", "campaign", campaign_id, f"{updated.name} 캠페인을 수정했습니다.")
        return updated
    except Exception as exc:
        logger.warning("Supabase campaign update failed, using fallback data: %s", exc)
        LOCAL_CAMPAIGNS[campaign_id] = updated
        append_log("update", "campaign", campaign_id, f"{updated.name} 캠페인을 수정했습니다.")
        return updated


def list_recommendations() -> list[RecommendationItem]:
    client = get_supabase()
    if client is None:
        return RECOMMENDATIONS

    try:
        response = client.table("recommendations").select("*").execute()
        return _rows_to_models(response.data or [], RecommendationItem)
    except Exception as exc:
        logger.warning("Supabase recommendations fetch failed, using fallback data: %s", exc)
        return RECOMMENDATIONS


def list_search_documents() -> list[SearchDocument]:
    client = get_supabase()
    if client is None:
        return list(LOCAL_SEARCH_DOCUMENTS.values())

    try:
        response = client.table("search_documents").select("*").execute()
        return _rows_to_models(response.data or [], SearchDocument)
    except Exception as exc:
        logger.warning("Supabase search fetch failed, using fallback data: %s", exc)
        return list(LOCAL_SEARCH_DOCUMENTS.values())


def create_search_document(payload: SearchDocumentCreate) -> SearchDocument:
    document = SearchDocument(id=f"doc-{uuid.uuid4().hex[:10]}", **payload.model_dump())
    client = get_supabase()
    if client is None:
        LOCAL_SEARCH_DOCUMENTS[document.id] = document
        append_log("create", "search_document", document.id, f"{document.title} 문서를 등록했습니다.")
        return document

    try:
        client.table("search_documents").insert(document.model_dump()).execute()
        append_log("create", "search_document", document.id, f"{document.title} 문서를 등록했습니다.")
        return document
    except Exception as exc:
        logger.warning("Supabase search document create failed, using fallback data: %s", exc)
        LOCAL_SEARCH_DOCUMENTS[document.id] = document
        append_log("create", "search_document", document.id, f"{document.title} 문서를 등록했습니다.")
        return document


def update_search_document(document_id: str, payload: SearchDocumentUpdate) -> SearchDocument | None:
    current = next((item for item in list_search_documents() if item.id == document_id), None)
    if current is None:
        return None

    updated = current.model_copy(update=payload.model_dump(exclude_none=True))
    client = get_supabase()
    if client is None:
        LOCAL_SEARCH_DOCUMENTS[document_id] = updated
        append_log("update", "search_document", document_id, f"{updated.title} 문서를 수정했습니다.")
        return updated

    try:
        client.table("search_documents").update(payload.model_dump(exclude_none=True)).eq("id", document_id).execute()
        append_log("update", "search_document", document_id, f"{updated.title} 문서를 수정했습니다.")
        return updated
    except Exception as exc:
        logger.warning("Supabase search document update failed, using fallback data: %s", exc)
        LOCAL_SEARCH_DOCUMENTS[document_id] = updated
        append_log("update", "search_document", document_id, f"{updated.title} 문서를 수정했습니다.")
        return updated


def delete_search_document(document_id: str) -> bool:
    current = next((item for item in list_search_documents() if item.id == document_id), None)
    if current is None:
        return False

    client = get_supabase()
    if client is None:
        LOCAL_SEARCH_DOCUMENTS.pop(document_id, None)
        append_log("delete", "search_document", document_id, f"{current.title} 문서를 삭제했습니다.")
        return True

    try:
        client.table("search_documents").delete().eq("id", document_id).execute()
        append_log("delete", "search_document", document_id, f"{current.title} 문서를 삭제했습니다.")
        return True
    except Exception as exc:
        logger.warning("Supabase search document delete failed, using fallback data: %s", exc)
        LOCAL_SEARCH_DOCUMENTS.pop(document_id, None)
        append_log("delete", "search_document", document_id, f"{current.title} 문서를 삭제했습니다.")
        return True


def get_recommendation_policy() -> RecommendationPolicy:
    client = get_supabase()
    if client is None:
        return LOCAL_POLICY

    try:
        response = client.table("recommendation_policies").select("*").limit(1).execute()
        rows = response.data or []
        return RecommendationPolicy(**rows[0]) if rows else LOCAL_POLICY
    except Exception as exc:
        logger.warning("Supabase policy fetch failed, using fallback data: %s", exc)
        return LOCAL_POLICY


def update_recommendation_policy(payload: RecommendationPolicy) -> RecommendationPolicy:
    global LOCAL_POLICY
    LOCAL_POLICY = payload
    client = get_supabase()
    if client is None:
        append_log("update", "recommendation_policy", payload.id, "추천 정책을 저장했습니다.")
        return LOCAL_POLICY

    try:
        client.table("recommendation_policies").upsert(payload.model_dump()).execute()
        append_log("update", "recommendation_policy", payload.id, "추천 정책을 저장했습니다.")
        return LOCAL_POLICY
    except Exception as exc:
        logger.warning("Supabase policy update failed, using fallback data: %s", exc)
        append_log("update", "recommendation_policy", payload.id, "추천 정책을 저장했습니다.")
        return LOCAL_POLICY


def list_operation_logs() -> list[OperationLog]:
    client = get_supabase()
    if client is None:
        return LOCAL_LOGS

    try:
        response = client.table("operation_logs").select("*").order("created_at", desc=True).limit(50).execute()
        return _rows_to_models(response.data or [], OperationLog)
    except Exception as exc:
        logger.warning("Supabase logs fetch failed, using fallback data: %s", exc)
        return LOCAL_LOGS
