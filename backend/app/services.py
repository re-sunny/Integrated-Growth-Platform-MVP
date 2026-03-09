import csv
import io
from pathlib import Path

from openpyxl import load_workbook

from .ml import DECISION_MODEL, build_features, model_spec
from .repository import (
    append_log,
    create_campaign,
    create_search_document,
    delete_search_document,
    get_campaign,
    get_recommendation_policy,
    list_operation_logs,
    list_campaigns,
    list_recommendations,
    list_search_documents,
    update_recommendation_policy,
    update_search_document,
    update_campaign,
)
from .schemas import (
    Alert,
    CampaignCreate,
    CampaignUpdate,
    OperationLog,
    DecisionRequest,
    DecisionResponse,
    RecommendationPolicy,
    RecommendationPolicyUpdate,
    SimulationRequest,
    SimulationResponse,
    SearchDocumentCreate,
    SearchDocumentUpdate,
    Suggestion,
    UploadResult,
)


def get_overview() -> dict:
    campaigns = list_campaigns()
    total_budget = sum(item.budget for item in campaigns)
    avg_roas = round(sum(item.roas for item in campaigns) / len(campaigns), 2)
    avg_margin = round(sum(item.margin for item in campaigns) / len(campaigns), 2)
    deployment_modes = ["on-prem", "cloud", "hybrid"]
    return {
        "platform": "Hybrid Growth Engine",
        "deployment_modes": deployment_modes,
        "total_budget": total_budget,
        "avg_roas": avg_roas,
        "avg_margin": avg_margin,
        "active_campaigns": len(campaigns),
        "search_nodes": 12,
        "decision_latency_ms": 42,
        "model": model_spec(),
        "auth_mode": "none",
    }


def search_documents(query: str) -> list[dict]:
    search_index = list_search_documents()
    terms = [term.strip().lower() for term in query.split() if term.strip()]
    if not terms:
        return [item.model_dump() for item in search_index]

    matches = []
    for item in search_index:
        haystack = " ".join([item.title, item.description, *item.keywords]).lower()
        hits = sum(1 for term in terms if term in haystack)
        if hits:
            boosted_score = round(item.score + hits * 0.02, 3)
            payload = item.model_dump()
            payload["score"] = boosted_score
            matches.append(payload)

    return sorted(matches, key=lambda item: item["score"], reverse=True)


def recommend_items(limit: int = 3) -> list[dict]:
    policy = get_recommendation_policy()
    recommendations = list_recommendations()

    def score(item):
        inventory_bonus = policy.inventory_boost if (policy.prioritize_inventory and item.inventory == "high") else 0
        relevance_component = item.relevance * (policy.relevance_weight if policy.prioritize_relevance else 0.2)
        margin_component = item.margin * (policy.margin_weight if policy.prioritize_margin else 0.1)
        return relevance_component + margin_component + inventory_bonus

    ranked = sorted(
        recommendations,
        key=score,
        reverse=True,
    )
    return [item.model_dump() for item in ranked[:limit]]


def decide_action(request: DecisionRequest) -> DecisionResponse:
    campaigns = list_campaigns()
    campaign = next((item for item in campaigns if item.id == request.campaign_id), None)
    if campaign is None:
        return DecisionResponse(
            campaign_id=request.campaign_id,
            recommended_action="inspect_campaign",
            confidence=0.1,
            expected_roas_lift=0.0,
            expected_profit_lift=0.0,
            rationale=["Campaign not found in active memory set."],
        )

    features = build_features(campaign, request)
    probability = DECISION_MODEL.predict_probability(features)
    confidence = round(min(0.99, probability), 3)
    roas_lift = round(campaign.roas * (0.03 + probability * 0.06), 2)
    profit_lift = round((campaign.margin * 100) * (0.04 + probability * 0.1), 2)

    action = "scale_bid_and_promote_high_margin"
    if request.user_intent == "discover":
        action = "expand_audience_and_test_creatives"
    if request.user_intent == "retain":
        action = "prioritize_loyalty_offer"

    rationale = [
        f"Model: {DECISION_MODEL.name} v{DECISION_MODEL.version}.",
        f"Predicted uplift probability is {probability:.2f} from local inference.",
        f"Profitability weight is {request.profitability_weight:.2f} with margin {campaign.margin:.2f}.",
    ]

    return DecisionResponse(
        campaign_id=campaign.id,
        recommended_action=action,
        confidence=confidence,
        expected_roas_lift=roas_lift,
        expected_profit_lift=profit_lift,
        rationale=rationale,
    )


def list_model_spec() -> dict:
    return model_spec()


def create_campaign_record(payload: CampaignCreate) -> dict:
    return create_campaign(payload).model_dump()


def update_campaign_record(campaign_id: str, payload: CampaignUpdate) -> dict | None:
    campaign = update_campaign(campaign_id, payload)
    return campaign.model_dump() if campaign else None


def get_alerts() -> list[dict]:
    alerts: list[Alert] = []
    for campaign in list_campaigns():
        if campaign.status == "paused":
            alerts.append(
                Alert(
                    id=f"alert-{campaign.id}-paused",
                    title="중지된 캠페인 점검 필요",
                    severity="warning",
                    summary=f"{campaign.name} 캠페인이 멈춰 있어 기회 손실 가능성이 있습니다.",
                    metric="status",
                    campaign_id=campaign.id,
                )
            )
        if campaign.roas < 4.0:
            alerts.append(
                Alert(
                    id=f"alert-{campaign.id}-roas",
                    title="성과 저하 신호",
                    severity="critical" if campaign.roas < 3.5 else "warning",
                    summary=f"{campaign.name}의 ROAS가 낮아 예산 재배분이 필요합니다.",
                    metric="roas",
                    campaign_id=campaign.id,
                )
            )
        if campaign.margin < 0.32:
            alerts.append(
                Alert(
                    id=f"alert-{campaign.id}-margin",
                    title="수익성 방어 필요",
                    severity="warning",
                    summary=f"{campaign.name}의 마진이 낮아 추천 우선순위 조정이 필요합니다.",
                    metric="margin",
                    campaign_id=campaign.id,
                )
            )
    return [item.model_dump() for item in alerts[:6]]


def get_suggestions() -> list[dict]:
    suggestions: list[Suggestion] = []
    campaigns = sorted(list_campaigns(), key=lambda item: item.roas, reverse=True)
    if campaigns:
        top = campaigns[0]
        suggestions.append(
            Suggestion(
                id=f"suggestion-scale-{top.id}",
                title="고성과 캠페인 확대",
                summary=f"{top.name}은 가장 높은 성과를 보이고 있어 예산 확대 우선 후보입니다.",
                impact="high",
                campaign_id=top.id,
            )
        )
    for campaign in campaigns:
        if campaign.status == "paused":
            suggestions.append(
                Suggestion(
                    id=f"suggestion-resume-{campaign.id}",
                    title="중지 캠페인 재검토",
                    summary=f"{campaign.name}의 소재와 타겟을 조정한 뒤 재가동을 검토하세요.",
                    impact="medium",
                    campaign_id=campaign.id,
                )
            )
            break
    low_margin = next((item for item in campaigns if item.margin < 0.35), None)
    if low_margin:
        suggestions.append(
            Suggestion(
                id=f"suggestion-profit-{low_margin.id}",
                title="수익성 중심 운영 전환",
                summary=f"{low_margin.name}은 수익성 보완이 필요해 고마진 구성을 우선하는 편이 좋습니다.",
                impact="medium",
                campaign_id=low_margin.id,
            )
        )
    return [item.model_dump() for item in suggestions[:4]]


def run_simulation(payload: SimulationRequest) -> dict | None:
    campaign = get_campaign(payload.campaign_id)
    if campaign is None:
        return None

    projected_budget = round(campaign.budget * (1 + payload.budget_delta_pct / 100), 2)
    projected_margin = max(0, min(0.95, round(campaign.margin * (1 + payload.margin_delta_pct / 100), 3)))
    projected_audience_fit = max(
        0, min(1, round(campaign.audience_fit * (1 + payload.audience_fit_delta_pct / 100), 3))
    )

    strategy_bonus = {
        "balanced": 0.0,
        "growth": 0.22,
        "profit": 0.18,
        "retention": 0.12,
    }[payload.strategy]
    projected_roas = round(
        campaign.roas * (1 + payload.budget_delta_pct * 0.0015 + payload.audience_fit_delta_pct * 0.002 + strategy_bonus),
        2,
    )
    projected_confidence = round(
        min(0.99, 0.45 + projected_audience_fit * 0.25 + projected_margin * 0.2 + strategy_bonus * 0.3),
        2,
    )

    if payload.strategy == "growth":
        summary = "시장 확장에 초점을 맞춘 시나리오로, 성과 확대 여지가 큽니다."
    elif payload.strategy == "profit":
        summary = "수익성 방어를 우선한 시나리오로, 안정적 운영에 적합합니다."
    elif payload.strategy == "retention":
        summary = "기존 고객 유지 관점에서 재구매와 충성도 강화에 적합합니다."
    else:
        summary = "성과와 수익성의 균형을 고려한 기본 시나리오입니다."

    return SimulationResponse(
        campaign_id=campaign.id,
        original_budget=campaign.budget,
        projected_budget=projected_budget,
        projected_roas=projected_roas,
        projected_margin=projected_margin,
        projected_confidence=projected_confidence,
        summary=summary,
    ).model_dump()


def list_search_documents_full() -> list[dict]:
    return [item.model_dump() for item in list_search_documents()]


def create_search_document_record(payload: SearchDocumentCreate) -> dict:
    return create_search_document(payload).model_dump()


def update_search_document_record(document_id: str, payload: SearchDocumentUpdate) -> dict | None:
    updated = update_search_document(document_id, payload)
    return updated.model_dump() if updated else None


def delete_search_document_record(document_id: str) -> bool:
    return delete_search_document(document_id)


def get_policy() -> dict:
    return get_recommendation_policy().model_dump()


def save_policy(payload: RecommendationPolicyUpdate) -> dict:
    data = RecommendationPolicy(**payload.model_dump())
    return update_recommendation_policy(data).model_dump()


def get_logs() -> list[dict]:
    return [item.model_dump() for item in list_operation_logs()]


def upload_campaigns_csv(content: bytes) -> dict:
    decoded = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))
    inserted = 0
    skipped = 0
    for row in reader:
        name = (row.get("name") or "").strip()
        if not name:
            skipped += 1
            continue
        payload = CampaignCreate(
            name=name,
            channel=(row.get("channel") or "commerce").strip(),
            status=(row.get("status") or "draft").strip(),
            goal=(row.get("goal") or "growth").strip(),
            budget=float(row.get("budget") or 50000),
            roas=float(row.get("roas") or 4.0),
            ctr=float(row.get("ctr") or 0.05),
            margin=float(row.get("margin") or 0.3),
            audience_fit=float(row.get("audience_fit") or 0.7),
        )
        create_campaign(payload)
        inserted += 1
    append_log("upload", "campaigns", "bulk", f"캠페인 CSV를 업로드했습니다. {inserted}건 반영.")
    return UploadResult(entity="campaigns", inserted=inserted, skipped=skipped).model_dump()


def upload_search_csv(content: bytes) -> dict:
    decoded = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))
    inserted = 0
    skipped = 0
    for row in reader:
        title = (row.get("title") or "").strip()
        if not title:
            skipped += 1
            continue
        keywords = [item.strip() for item in (row.get("keywords") or "").split(",") if item.strip()]
        payload = SearchDocumentCreate(
            title=title,
            description=(row.get("description") or "").strip(),
            keywords=keywords,
            score=float(row.get("score") or 0.8),
        )
        create_search_document(payload)
        inserted += 1
    append_log("upload", "search_documents", "bulk", f"검색 문서 CSV를 업로드했습니다. {inserted}건 반영.")
    return UploadResult(entity="search_documents", inserted=inserted, skipped=skipped).model_dump()


def _read_excel_rows(content: bytes) -> list[dict]:
    workbook = load_workbook(io.BytesIO(content), data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(item).strip() if item is not None else "" for item in rows[0]]
    records = []
    for row in rows[1:]:
        if row is None:
            continue
        values = {headers[index]: row[index] for index in range(min(len(headers), len(row))) if headers[index]}
        records.append(values)
    return records


def upload_campaigns_file(content: bytes, filename: str) -> dict:
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".csv":
        return upload_campaigns_csv(content)

    rows = _read_excel_rows(content)
    inserted = 0
    skipped = 0
    for row in rows:
        name = str(row.get("name") or "").strip()
        if not name:
            skipped += 1
            continue
        payload = CampaignCreate(
            name=name,
            channel=str(row.get("channel") or "commerce").strip(),
            status=str(row.get("status") or "draft").strip(),
            goal=str(row.get("goal") or "growth").strip(),
            budget=float(row.get("budget") or 50000),
            roas=float(row.get("roas") or 4.0),
            ctr=float(row.get("ctr") or 0.05),
            margin=float(row.get("margin") or 0.3),
            audience_fit=float(row.get("audience_fit") or 0.7),
        )
        create_campaign(payload)
        inserted += 1
    append_log("upload", "campaigns", "bulk", f"캠페인 Excel 파일을 업로드했습니다. {inserted}건 반영.")
    return UploadResult(entity="campaigns", inserted=inserted, skipped=skipped).model_dump()


def upload_search_file(content: bytes, filename: str) -> dict:
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".csv":
        return upload_search_csv(content)

    rows = _read_excel_rows(content)
    inserted = 0
    skipped = 0
    for row in rows:
        title = str(row.get("title") or "").strip()
        if not title:
            skipped += 1
            continue
        raw_keywords = row.get("keywords") or ""
        keywords = [item.strip() for item in str(raw_keywords).split(",") if item.strip()]
        payload = SearchDocumentCreate(
            title=title,
            description=str(row.get("description") or "").strip(),
            keywords=keywords,
            score=float(row.get("score") or 0.8),
        )
        create_search_document(payload)
        inserted += 1
    append_log("upload", "search_documents", "bulk", f"검색 문서 Excel 파일을 업로드했습니다. {inserted}건 반영.")
    return UploadResult(entity="search_documents", inserted=inserted, skipped=skipped).model_dump()
