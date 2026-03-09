from dataclasses import dataclass

from .schemas import Campaign, DecisionRequest


@dataclass(frozen=True)
class LogisticRegressionModel:
    name: str
    version: str
    target: str
    intercept: float
    weights: dict[str, float]

    def predict_probability(self, features: dict[str, float]) -> float:
        z = self.intercept
        for key, value in features.items():
            z += self.weights.get(key, 0.0) * value
        return 1.0 / (1.0 + (2.718281828459045 ** (-z)))


DECISION_MODEL = LogisticRegressionModel(
    name="Logistic Regression",
    version="1.0.0",
    target="conversion_profitability_uplift",
    intercept=-0.42,
    weights={
        "roas": 0.31,
        "ctr": 3.4,
        "margin": 1.8,
        "audience_fit": 1.6,
        "intent_score": 1.25,
        "inventory_pressure": 0.72,
        "profitability_weight": 1.14,
    },
)


def build_features(campaign: Campaign, request: DecisionRequest) -> dict[str, float]:
    intent_score = {
        "discover": 0.25,
        "compare": 0.5,
        "buy": 0.95,
        "retain": 0.7,
    }[request.user_intent]
    return {
        "roas": campaign.roas / 10,
        "ctr": campaign.ctr,
        "margin": campaign.margin,
        "audience_fit": campaign.audience_fit,
        "intent_score": intent_score,
        "inventory_pressure": request.inventory_pressure,
        "profitability_weight": request.profitability_weight,
    }


def model_spec() -> dict:
    return {
        "name": DECISION_MODEL.name,
        "version": DECISION_MODEL.version,
        "target": DECISION_MODEL.target,
        "features": list(DECISION_MODEL.weights.keys()),
        "deployment": "local inference inside FastAPI",
    }
