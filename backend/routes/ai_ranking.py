from fastapi import APIRouter
from pydantic import BaseModel


class RestaurantScoreRequest(BaseModel):
    restaurant_id: str
    item_ids: list[str]


class CustomerScoreRequest(BaseModel):
    customer_id: str
    item_ids: list[str]


class FinalRankingRequest(BaseModel):
    restaurant_id: str
    customer_id: str
    item_ids: list[str]


router = APIRouter(prefix="/api/ai", tags=["AI Ranking"])


@router.post("/menu-ranking/restaurant-score")
async def get_restaurant_score(payload: RestaurantScoreRequest):
    scores: dict[str, float] = {}

    for item_id in payload.item_ids:
        profitability_score = 75 + hash(item_id) % 30 if item_id else 50
        inventory_score = 60 + hash(item_id) % 40 if item_id else 50
        seasonal_boost = 10

        combined_score = (
            (profitability_score * 0.4)
            + (inventory_score * 0.3)
            + (seasonal_boost * 0.3)
        )
        scores[item_id] = min(round(combined_score, 2), 100)

    return {"scores": scores}


@router.post("/menu-ranking/customer-score")
async def get_customer_score(payload: CustomerScoreRequest):
    scores: dict[str, float] = {}

    for item_id in payload.item_ids:
        base_score = 50
        recency_boost = 30 if hash(item_id) % 3 == 0 else 10
        semantic_similarity = hash(item_id) % 20

        combined_score = base_score + recency_boost + semantic_similarity
        scores[item_id] = min(round(combined_score, 2), 100)

    return {"scores": scores}


@router.post("/menu-ranking/final")
async def get_final_ranking(payload: FinalRankingRequest):
    restaurant_scores: dict[str, float] = {}
    customer_scores: dict[str, float] = {}

    for item_id in payload.item_ids:
        profitability_score = 75 + hash(item_id) % 30 if item_id else 50
        inventory_score = 60 + hash(item_id) % 40 if item_id else 50
        seasonal_boost = 10
        r_score = min(
            (profitability_score * 0.4)
            + (inventory_score * 0.3)
            + (seasonal_boost * 0.3),
            100,
        )
        restaurant_scores[item_id] = round(r_score, 2)

        base_score = 50
        recency_boost = 30 if hash(item_id) % 3 == 0 else 10
        semantic_similarity = hash(item_id) % 20
        c_score = min(base_score + recency_boost + semantic_similarity, 100)
        customer_scores[item_id] = round(c_score, 2)

    final_ranking: list[dict[str, float | str]] = []
    for item_id in payload.item_ids:
        r = restaurant_scores.get(item_id, 50)
        c = customer_scores.get(item_id, 50)
        final_score = (0.6 * r) + (0.4 * c)

        final_ranking.append(
            {
                "item_id": item_id,
                "final_score": round(final_score, 2),
                "restaurant_score": r,
                "customer_score": c,
            }
        )

    final_ranking.sort(key=lambda x: x["final_score"], reverse=True)

    return {
        "ranking": final_ranking,
        "formula": "Final Score = 0.6 x Restaurant Score + 0.4 x Customer Score",
    }
