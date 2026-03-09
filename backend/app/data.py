from .schemas import Campaign, RecommendationItem, SearchDocument


CAMPAIGNS = [
    Campaign(
        id="cmp-enterprise-search",
        name="Enterprise Search Acceleration",
        channel="search",
        status="active",
        goal="growth",
        budget=120000,
        roas=4.8,
        ctr=0.078,
        margin=0.33,
        audience_fit=0.92,
    ),
    Campaign(
        id="cmp-retail-reco",
        name="Retail Recommendation Boost",
        channel="commerce",
        status="active",
        goal="profit",
        budget=95000,
        roas=5.4,
        ctr=0.086,
        margin=0.37,
        audience_fit=0.88,
    ),
    Campaign(
        id="cmp-b2b-pipeline",
        name="B2B Pipeline Expansion",
        channel="crm",
        status="paused",
        goal="retention",
        budget=60000,
        roas=3.7,
        ctr=0.051,
        margin=0.41,
        audience_fit=0.79,
    ),
]


RECOMMENDATIONS = [
    RecommendationItem(
        id="rec-1",
        title="Dynamic product bundle",
        category="upsell",
        relevance=0.95,
        margin=0.34,
        inventory="high",
    ),
    RecommendationItem(
        id="rec-2",
        title="Premium plan upgrade",
        category="subscription",
        relevance=0.89,
        margin=0.51,
        inventory="medium",
    ),
    RecommendationItem(
        id="rec-3",
        title="Retention recovery offer",
        category="crm",
        relevance=0.81,
        margin=0.28,
        inventory="high",
    ),
]


SEARCH_INDEX = [
    SearchDocument(
        id="doc-1",
        title="Unified campaign orchestration",
        description="Coordinate ads, recommendations, and search ranking in one control plane.",
        keywords=["ads", "recommendation", "search", "orchestration", "platform"],
        score=0.93,
    ),
    SearchDocument(
        id="doc-2",
        title="Hybrid deployment runtime",
        description="Deploy the same decision engine on cloud or on-prem with policy controls.",
        keywords=["hybrid", "cloud", "on-prem", "runtime", "policy"],
        score=0.9,
    ),
    SearchDocument(
        id="doc-3",
        title="Real-time profitability optimizer",
        description="Balance user relevance with margin protection using online scoring.",
        keywords=["real-time", "optimizer", "profitability", "ai", "ranking"],
        score=0.96,
    ),
]
