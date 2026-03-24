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
async def get_restaurant_score(
    payload: RestaurantScoreRequest,
):
    """
    Calculate restaurant score for menu items based on:
    - Profitability
    - Inventory status
    - Weather, Time, Season, Festivals (mock data for now)
    
    Returns: {item_id: score (0-100)}
    """
    scores = {}
    
    # Mock scoring logic - can be enhanced with DB queries
    for item_id in payload.item_ids:
        # Base profitability score (mock)
        profitability_score = 75 + hash(item_id) % 30 if item_id else 50
        
        # Inventory score (mock) - 0-100
        inventory_score = 60 + hash(item_id) % 40 if item_id else 50
        
        # Seasonal boost (mock)
        seasonal_boost = 10
        
        # Weighted combination: 40% profitability + 30% inventory + 30% seasonal
        combined_score = (
            (profitability_score * 0.4) +
            (inventory_score * 0.3) +
            (seasonal_boost * 0.3)
        )
        
        scores[item_id] = min(round(combined_score, 2), 100)
    
    return {"scores": scores}


@router.post("/menu-ranking/customer-score")
async def get_customer_score(
    payload: CustomerScoreRequest,
):
    """
    Calculate customer score for menu items based on:
    - Past orders
    - Recent preferences (recency-weighted)
    - Semantic similarity (via embeddings in production)
    
    Returns: {item_id: score (0-100)}
    """
    scores = {}
    
    # Mock customer score logic - in production, query past_orders table
    # and use OpenAI embeddings + Pinecone for semantic search
    for item_id in payload.item_ids:
        # Simulate that customer has ordered some items before
        # Items with similar hash get higher similarity boost
        base_score = 50
        
        # Mock recency weight (past 7 days vs older)
        if hash(item_id) % 3 == 0:  # Simulate some recent orders
            recency_boost = 30
        else:
            recency_boost = 10
        
        # Mock semantic similarity using embeddings
        semantic_similarity = (hash(item_id) % 20)
        
        combined_score = base_score + recency_boost + semantic_similarity
        scores[item_id] = min(round(combined_score, 2), 100)
    
    return {"scores": scores}


@router.post("/menu-ranking/final")
async def get_final_ranking(
    payload: FinalRankingRequest,
):
    """
    Combine restaurant and customer scores using formula:
    Final Score = 0.6 × Restaurant Score + 0.4 × Customer Score
    
    Returns: Ranked list of items sorted by final score (highest first)
    """
    
    # Get scores from both endpoints
    # In production, these would be direct DB queries or service calls
    restaurant_scores = {}
    customer_scores = {}
    
    for item_id in payload.item_ids:
        # Restaurant score: 40% profitability + 30% inventory + 30% seasonal
        profitability_score = 75 + hash(item_id) % 30 if item_id else 50
        inventory_score = 60 + hash(item_id) % 40 if item_id else 50
        seasonal_boost = 10
        r_score = min(
            (profitability_score * 0.4) + (inventory_score * 0.3) + (seasonal_boost * 0.3),
            100
        )
        restaurant_scores[item_id] = round(r_score, 2)
        
        # Customer score: base + recency + semantic
        base_score = 50
        recency_boost = 30 if hash(item_id) % 3 == 0 else 10
        semantic_similarity = hash(item_id) % 20
        c_score = min(base_score + recency_boost + semantic_similarity, 100)
        customer_scores[item_id] = round(c_score, 2)
    
    # Calculate final scores and sort
    final_ranking = []
    for item_id in payload.item_ids:
        r = restaurant_scores.get(item_id, 50)
        c = customer_scores.get(item_id, 50)
        final_score = (0.6 * r) + (0.4 * c)
        
        final_ranking.append({
            "item_id": item_id,
            "final_score": round(final_score, 2),
            "restaurant_score": r,
            "customer_score": c
        })
    
    # Sort by final score descending
    final_ranking.sort(key=lambda x: x['final_score'], reverse=True)
    
    return {
        "ranking": final_ranking,
        "formula": "Final Score = 0.6 × Restaurant Score + 0.4 × Customer Score"
    }
