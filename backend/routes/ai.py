from __future__ import annotations

import os
import math
import re
import hashlib
from difflib import SequenceMatcher
from collections import Counter
from typing import Any
from uuid import UUID

import sqlalchemy as sa
from fastapi import APIRouter, Depends, HTTPException, Query
from openai import OpenAI
from pydantic import BaseModel
from sqlmodel import Session
from twilio.rest import Client
from config import config
from database import get_session

router = APIRouter(prefix="/ai", tags=["ai"])

EMBED_MODEL = "text-embedding-3-small"
EMBED_DIM = 1536
EMBED_PROVIDER = (config.get("EMBEDDING_PROVIDER") or os.getenv("EMBEDDING_PROVIDER") or "auto").lower()
PROMO_MODEL = "gpt-5.4-nano"
ALLOWED_PREVIEW_PHONE = "7352075812"
PROMO_MAX_CHARS = int(config.get("MARKETING_SMS_MAX_CHARS") or os.getenv("MARKETING_SMS_MAX_CHARS") or 150)
PROMO_MAX_TOKENS = int(config.get("MARKETING_SMS_MAX_TOKENS") or os.getenv("MARKETING_SMS_MAX_TOKENS") or 80)
PROMO_MAX_WORDS = int(config.get("MARKETING_SMS_MAX_WORDS") or os.getenv("MARKETING_SMS_MAX_WORDS") or 20)


def _get_openai_client() -> OpenAI:
    api_key = config.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured")
    return OpenAI(api_key=api_key)


def _raise_openai_unavailable(exc: Exception) -> None:
    message = str(exc)
    if "insufficient_quota" in message or "exceeded your current quota" in message:
        raise HTTPException(
            status_code=503,
            detail="OpenAI quota is exhausted. Add billing or use a key with available quota.",
        )
    raise HTTPException(status_code=503, detail=f"OpenAI request failed: {message}")


def _is_quota_error(exc: Exception) -> bool:
    message = str(exc)
    return "insufficient_quota" in message or "exceeded your current quota" in message


def _build_fallback_sms(top_dishes: list[str]) -> str:
    if not top_dishes:
        return "Hi! We miss serving you. Try our chef specials today and get a complimentary dessert on orders above Rs 799."
    dishes = ", ".join(top_dishes[:2])
    return (
        f"Hi! Based on your recent orders of {dishes}, we have fresh specials waiting for you. "
        "Order today and enjoy a complimentary dessert on orders above Rs 799."
    )


def _normalize_sms_text(message: str) -> str:
    # Keep SMS output single-segment friendly by forcing compact ASCII text and a hard cap.
    ascii_message = message.encode("ascii", errors="ignore").decode("ascii")
    compact = re.sub(r"\s+", " ", ascii_message).strip()

    # Enforce a hard word budget first so large generations cannot burn quota.
    if PROMO_MAX_WORDS > 0:
        words = compact.split(" ") if compact else []
        if len(words) > PROMO_MAX_WORDS:
            compact = " ".join(words[:PROMO_MAX_WORDS]).rstrip(".,;:!?") + "..."

    if len(compact) <= PROMO_MAX_CHARS:
        return compact
    if PROMO_MAX_CHARS <= 3:
        return compact[:PROMO_MAX_CHARS]
    return compact[: PROMO_MAX_CHARS - 3].rstrip() + "..."


def _count_words(message: str) -> int:
    normalized = re.sub(r"\s+", " ", message).strip()
    if not normalized:
        return 0
    return len(normalized.split(" "))


def _rewrite_sms_to_word_limit(*, client: OpenAI, message: str) -> str:
    """Best-effort single rewrite pass to keep full meaning within configured word cap."""
    if PROMO_MAX_WORDS <= 0 or _count_words(message) <= PROMO_MAX_WORDS:
        return message

    prompt = (
        f"Rewrite this SMS into one complete sentence with at most {PROMO_MAX_WORDS} words. "
        "Keep intent and call-to-action. Use plain ASCII only. No emojis. "
        f"Original SMS: {message}"
    )
    try:
        completion = client.chat.completions.create(
            model=PROMO_MODEL,
            messages=[
                {"role": "system", "content": "You rewrite restaurant SMS copy under strict word limits."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_completion_tokens=min(PROMO_MAX_TOKENS, 40),
        )
        rewritten = completion.choices[0].message.content or ""
        return rewritten.strip() or message
    except Exception:
        return message


def _digits_only(value: str) -> str:
    return "".join(ch for ch in value if ch.isdigit())


def _is_allowed_phone(phone: str) -> bool:
    digits = _digits_only(phone)
    return digits == ALLOWED_PREVIEW_PHONE or digits.endswith(ALLOWED_PREVIEW_PHONE)


def _send_sms_via_twilio(*, to_phone: str, message: str) -> None:
    account_sid = config.get("TWILIO_ACCOUNT_SID") or os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = config.get("TWILIO_AUTH_TOKEN") or os.getenv("TWILIO_AUTH_TOKEN")
    from_phone = config.get("TWILIO_FROM_PHONE") or os.getenv("TWILIO_FROM_PHONE")

    if not account_sid or not auth_token or not from_phone:
        raise HTTPException(
            status_code=500,
            detail=(
                "Twilio is not configured. Set TWILIO_ACCOUNT_SID, "
                "TWILIO_AUTH_TOKEN, and TWILIO_FROM_PHONE."
            ),
        )

    try:
        from twilio.rest import Client  # Imported lazily to avoid hard startup failure.
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Twilio SDK is unavailable: {exc}",
        )

    try:
        client = Client(account_sid, auth_token)
        client.messages.create(from_=from_phone, body=message, to=to_phone)
    except Exception as exc:
        clean_message = re.sub(r"\x1b\[[0-9;]*m", "", str(exc))
        raise HTTPException(status_code=503, detail=f"SMS send failed: {clean_message}")


def _embedding_to_vector_literal(values: list[float]) -> str:
    return "[" + ",".join(f"{v:.8f}" for v in values) + "]"


def _tokenize_for_local_embedding(text: str) -> list[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    return [token for token in cleaned.split() if token]


def _local_embedding(text: str) -> list[float]:
    # Deterministic hash embedding: free and works without external APIs.
    vec = [0.0] * EMBED_DIM
    tokens = _tokenize_for_local_embedding(text)
    if not tokens:
        tokens = ["empty"]

    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        # Project each token into a few signed dimensions.
        for i in range(0, 32, 4):
            chunk = digest[i : i + 4]
            idx = int.from_bytes(chunk[:2], "big") % EMBED_DIM
            sign = 1.0 if (chunk[2] % 2 == 0) else -1.0
            magnitude = 1.0 + (chunk[3] / 255.0)
            vec[idx] += sign * magnitude

    norm = math.sqrt(sum(v * v for v in vec))
    if norm == 0:
        return vec
    return [v / norm for v in vec]


def _create_embedding_vector(text: str) -> tuple[list[float], str]:
    provider = EMBED_PROVIDER

    if provider == "local":
        return _local_embedding(text), "local"

    if provider in {"auto", "openai"}:
        try:
            client = _get_openai_client()
            embed = client.embeddings.create(model=EMBED_MODEL, input=text)
            return list(embed.data[0].embedding), "openai"
        except Exception as exc:
            if provider == "openai":
                _raise_openai_unavailable(exc)
            # auto mode falls back to local when quota/network/auth fails
            return _local_embedding(text), "local"

    # Unknown value: keep app functional with local mode.
    return _local_embedding(text), "local"


def _ensure_embedding_schema(session: Session) -> None:
    session.exec(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))
    session.exec(
        sa.text(
            """
            CREATE TABLE IF NOT EXISTS menu_embeddings (
                menu_id uuid PRIMARY KEY REFERENCES menu(id) ON DELETE CASCADE,
                restaurant_id uuid NOT NULL,
                dish_name text NOT NULL,
                embedding vector(1536) NOT NULL,
                updated_at timestamptz NOT NULL DEFAULT now()
            )
            """
        )
    )
    session.exec(
        sa.text(
            "CREATE INDEX IF NOT EXISTS idx_menu_embeddings_restaurant ON menu_embeddings(restaurant_id)"
        )
    )
    # Index creation can fail on empty/small tables in some setups; keep search functional anyway.
    try:
        session.exec(
            sa.text(
                """
                CREATE INDEX IF NOT EXISTS idx_menu_embeddings_embedding
                ON menu_embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)
                """
            )
        )
    except Exception:
        pass


def _menu_has_embeddings_column(session: Session) -> bool:
    result = session.execute(
        sa.text(
            """
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'menu'
                  AND column_name = 'embeddings'
            )
            """
        )
    ).scalar_one()
    return bool(result)


def try_upsert_menu_embedding(
    session: Session,
    *,
    menu_id: UUID,
    restaurant_id: UUID,
    dish_name: str,
) -> tuple[bool, str | None]:
    """Best-effort single-item embedding upsert used by menu CRUD flows."""
    try:
        _ensure_embedding_schema(session)
        has_menu_embeddings_column = _menu_has_embeddings_column(session)

        embedding_values, _provider = _create_embedding_vector(dish_name)
        vector_literal = _embedding_to_vector_literal(embedding_values)

        session.execute(
            sa.text(
                """
                INSERT INTO menu_embeddings (menu_id, restaurant_id, dish_name, embedding, updated_at)
                VALUES (:menu_id, :restaurant_id, :dish_name, CAST(:embedding AS vector), now())
                ON CONFLICT (menu_id)
                DO UPDATE SET
                    dish_name = EXCLUDED.dish_name,
                    restaurant_id = EXCLUDED.restaurant_id,
                    embedding = EXCLUDED.embedding,
                    updated_at = now()
                """
            ),
            {
                "menu_id": str(menu_id),
                "restaurant_id": str(restaurant_id),
                "dish_name": dish_name,
                "embedding": vector_literal,
            },
        )

        if has_menu_embeddings_column:
            session.execute(
                sa.text(
                    """
                    UPDATE menu
                    SET embeddings = CAST(:embedding AS vector)
                    WHERE id = CAST(:menu_id AS uuid)
                    """
                ),
                {
                    "menu_id": str(menu_id),
                    "embedding": vector_literal,
                },
            )

        session.commit()
        return True, None
    except Exception as exc:
        session.rollback()
        return False, str(exc)


def try_delete_menu_embedding(session: Session, *, menu_id: UUID) -> tuple[bool, str | None]:
    """Best-effort cleanup of embedding rows when a menu item is removed."""
    try:
        _ensure_embedding_schema(session)
        has_menu_embeddings_column = _menu_has_embeddings_column(session)

        session.execute(
            sa.text(
                """
                DELETE FROM menu_embeddings
                WHERE menu_id = CAST(:menu_id AS uuid)
                """
            ),
            {"menu_id": str(menu_id)},
        )

        if has_menu_embeddings_column:
            session.execute(
                sa.text(
                    """
                    UPDATE menu
                    SET embeddings = NULL
                    WHERE id = CAST(:menu_id AS uuid)
                    """
                ),
                {"menu_id": str(menu_id)},
            )

        session.commit()
        return True, None
    except Exception as exc:
        session.rollback()
        return False, str(exc)


def _normalize_search_text(value: str) -> str:
    return " ".join(value.lower().strip().split())


def _best_menu_name_match(candidates: list[str], query: str) -> tuple[str | None, float]:
    normalized_query = _normalize_search_text(query)
    best_name: str | None = None
    best_score = 0.0

    for candidate in candidates:
        normalized_candidate = _normalize_search_text(candidate)
        if not normalized_candidate:
            continue

        candidate_tokens = normalized_candidate.split()
        score = SequenceMatcher(None, normalized_query, normalized_candidate).ratio()
        for token in candidate_tokens:
            score = max(score, SequenceMatcher(None, normalized_query, token).ratio())

        if score > best_score:
            best_score = score
            best_name = candidate

    return best_name, best_score


def _resolve_typo_query(
    session: Session,
    query: str,
    restaurant_id: UUID | None,
    *,
    threshold: float = 0.35,
) -> str:
    normalized_query = _normalize_search_text(query)
    if len(normalized_query) < 3:
        return normalized_query

    if restaurant_id:
        rows = session.execute(
            sa.text(
                """
                SELECT name
                FROM menu
                WHERE is_deleted = false
                  AND is_available = true
                  AND restaurant_id = CAST(:restaurant_id AS uuid)
                """
            ),
            {"restaurant_id": str(restaurant_id)},
        ).all()
    else:
        rows = session.execute(
            sa.text(
                """
                SELECT name
                FROM menu
                WHERE is_deleted = false
                  AND is_available = true
                """
            )
        ).all()

    if not rows:
        return normalized_query

    corrected_name, score = _best_menu_name_match([str(row.name) for row in rows], normalized_query)
    if not corrected_name or score < threshold:
        return normalized_query

    if corrected_name.lower() == normalized_query.lower():
        return normalized_query

    return corrected_name


class ReindexResponse(BaseModel):
    indexed_count: int


class AiHealthResponse(BaseModel):
    database_ok: bool
    openai_key_configured: bool
    openai_check_ok: bool
    details: dict[str, Any]


@router.get("/health", response_model=AiHealthResponse)
def ai_health(
    deep_openai_check: bool = Query(False),
    session: Session = Depends(get_session),
):
    details: dict[str, Any] = {}

    database_ok = False
    try:
        session.exec(sa.text("SELECT 1"))
        database_ok = True
    except Exception as exc:
        details["database_error"] = str(exc)

    api_key = config.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    openai_key_configured = bool(api_key)
    openai_check_ok = False

    if openai_key_configured and deep_openai_check:
        try:
            client = _get_openai_client()
            # Tiny embedding call for connectivity/auth verification.
            _ = client.embeddings.create(model=EMBED_MODEL, input="health-check")
            openai_check_ok = True
        except Exception as exc:
            details["openai_error"] = str(exc)
    elif openai_key_configured:
        # Shallow mode validates only key presence.
        openai_check_ok = True

    details["embedding_provider"] = EMBED_PROVIDER
    if EMBED_PROVIDER in {"auto", "local"}:
        details["local_embedding_available"] = True

    return AiHealthResponse(
        database_ok=database_ok,
        openai_key_configured=openai_key_configured,
        openai_check_ok=openai_check_ok,
        details=details,
    )


@router.post("/semantic/reindex-menu", response_model=ReindexResponse)
def reindex_menu_embeddings(
    restaurant_id: UUID | None = None,
    session: Session = Depends(get_session),
):
    _ensure_embedding_schema(session)
    has_menu_embeddings_column = _menu_has_embeddings_column(session)

    if restaurant_id:
        rows = session.execute(
            sa.text(
                """
                SELECT id, restaurant_id, name
                FROM menu
                WHERE restaurant_id = :restaurant_id
                  AND is_deleted = false
                """
            ),
            {"restaurant_id": str(restaurant_id)},
        ).all()
    else:
        rows = session.execute(
            sa.text(
                """
                SELECT id, restaurant_id, name
                FROM menu
                WHERE is_deleted = false
                """
            )
        ).all()

    if not rows:
        return ReindexResponse(indexed_count=0)

    indexed_count = 0

    try:
        for row in rows:
            embedding_values, _provider = _create_embedding_vector(str(row.name))
            vector_literal = _embedding_to_vector_literal(embedding_values)

            session.execute(
                sa.text(
                    """
                    INSERT INTO menu_embeddings (menu_id, restaurant_id, dish_name, embedding, updated_at)
                    VALUES (:menu_id, :restaurant_id, :dish_name, CAST(:embedding AS vector), now())
                    ON CONFLICT (menu_id)
                    DO UPDATE SET
                        dish_name = EXCLUDED.dish_name,
                        restaurant_id = EXCLUDED.restaurant_id,
                        embedding = EXCLUDED.embedding,
                        updated_at = now()
                    """
                ),
                {
                    "menu_id": str(row.id),
                    "restaurant_id": str(row.restaurant_id),
                    "dish_name": row.name,
                    "embedding": vector_literal,
                },
            )

            if has_menu_embeddings_column:
                session.execute(
                    sa.text(
                        """
                        UPDATE menu
                        SET embeddings = CAST(:embedding AS vector)
                        WHERE id = CAST(:menu_id AS uuid)
                        """
                    ),
                    {
                        "menu_id": str(row.id),
                        "embedding": vector_literal,
                    },
                )
            indexed_count += 1
    except Exception as exc:
        if EMBED_PROVIDER == "openai":
            _raise_openai_unavailable(exc)
        raise HTTPException(status_code=503, detail=f"Embedding reindex failed: {exc}")

    session.commit()
    return ReindexResponse(indexed_count=indexed_count)


class SemanticDish(BaseModel):
    id: str
    name: str
    price: float
    image_base64: str | None = None
    similarity: float


class SemanticSearchResponse(BaseModel):
    query: str
    results: list[SemanticDish]


@router.get("/semantic/search", response_model=SemanticSearchResponse)
def semantic_search_menu(
    query: str = Query(..., min_length=2),
    restaurant_id: UUID | None = None,
    limit: int = Query(8, ge=1, le=30),
    min_similarity: float = Query(0.5, ge=0.0, le=1.0),
    session: Session = Depends(get_session),
):
    _ensure_embedding_schema(session)

    search_query = _resolve_typo_query(session, query, restaurant_id)

    query_vector_literal: str | None = None
    try:
        query_vector, _provider = _create_embedding_vector(search_query)
        query_vector_literal = _embedding_to_vector_literal(query_vector)
    except Exception as exc:
        if EMBED_PROVIDER == "openai":
            _raise_openai_unavailable(exc)

    if query_vector_literal is not None and restaurant_id:
        rows = session.execute(
            sa.text(
                """
                SELECT
                    m.id,
                    m.name,
                    m.price,
                    m.image_base64,
                    1 - (me.embedding <=> CAST(:query_embedding AS vector)) AS similarity
                FROM menu_embeddings me
                JOIN menu m ON m.id = me.menu_id
                WHERE me.restaurant_id = CAST(:restaurant_id AS uuid)
                  AND m.is_deleted = false
                  AND m.is_available = true
                ORDER BY me.embedding <=> CAST(:query_embedding AS vector)
                LIMIT :limit
                """
            ),
            {
                "restaurant_id": str(restaurant_id),
                "query_embedding": query_vector_literal,
                "limit": limit,
            },
        ).all()
    elif query_vector_literal is not None:
        rows = session.execute(
            sa.text(
                """
                SELECT
                    m.id,
                    m.name,
                    m.price,
                    m.image_base64,
                    1 - (me.embedding <=> CAST(:query_embedding AS vector)) AS similarity
                FROM menu_embeddings me
                JOIN menu m ON m.id = me.menu_id
                WHERE m.is_deleted = false
                  AND m.is_available = true
                ORDER BY me.embedding <=> CAST(:query_embedding AS vector)
                LIMIT :limit
                """
            ),
            {
                "query_embedding": query_vector_literal,
                "limit": limit,
            },
        ).all()
    else:
        rows = session.execute(
            sa.text(
                """
                SELECT
                    m.id,
                    m.name,
                    m.price,
                    m.image_base64,
                    CASE
                        WHEN lower(m.name) = lower(:query) THEN 0.99
                        WHEN lower(m.name) LIKE lower(:prefix_q) THEN 0.90
                        WHEN lower(m.name) LIKE lower(:contains_q) THEN 0.75
                                                ELSE 0.50
                    END AS similarity
                FROM menu m
                WHERE m.is_deleted = false
                  AND m.is_available = true
                                    AND m.name ILIKE :contains_q
                  AND (:restaurant_id IS NULL OR m.restaurant_id = CAST(:restaurant_id AS uuid))
                ORDER BY similarity DESC, m.name ASC
                LIMIT :limit
                """
            ),
            {
                "query": search_query,
                "prefix_q": f"{search_query}%",
                "contains_q": f"%{search_query}%",
                "restaurant_id": str(restaurant_id) if restaurant_id else None,
                "limit": limit,
            },
        ).all()

    filtered_results = [
        SemanticDish(
            id=str(row.id),
            name=row.name,
            price=float(row.price),
            image_base64=row.image_base64,
            similarity=float(row.similarity),
        )
        for row in rows
        if float(row.similarity) > min_similarity
    ]

    return SemanticSearchResponse(
        query=query,
        results=filtered_results,
    )


class MarketingPreviewRequest(BaseModel):
    phone: str


class MarketingPreviewResponse(BaseModel):
    phone: str
    order_count: int
    top_dishes: list[str]
    generated_message: str


class MarketingSendRequest(BaseModel):
    phone: str


class MarketingSendResponse(BaseModel):
    phone: str
    sent: bool
    provider: str
    generated_message: str


@router.post("/marketing/preview", response_model=MarketingPreviewResponse)
def marketing_preview(
    payload: MarketingPreviewRequest,
    session: Session = Depends(get_session),
):
    if not _is_allowed_phone(payload.phone):
        raise HTTPException(
            status_code=400,
            detail=f"Preview is restricted to {ALLOWED_PREVIEW_PHONE}",
        )

    rows = session.execute(
        sa.text(
            """
            SELECT m.name AS dish_name, o.quantity
            FROM orders o
            JOIN menu m ON m.id = o.menu_id
            WHERE o.customer_ph_no = :phone
            ORDER BY o.created_at DESC
            LIMIT 100
            """
        ),
        {"phone": payload.phone},
    ).all()

    if not rows:
        return MarketingPreviewResponse(
            phone=payload.phone,
            order_count=0,
            top_dishes=[],
            generated_message=_normalize_sms_text(
                "Hi! We miss serving you. Try our chef specials today and get a complimentary dessert on orders above Rs 799."
            ),
        )

    dish_counter: Counter[str] = Counter()
    order_count = len(rows)
    for row in rows:
        dish_counter[row.dish_name] += int(row.quantity)

    top_dishes = [name for name, _ in dish_counter.most_common(3)]

    prompt = (
        f"Generate one short promotional SMS (max {PROMO_MAX_WORDS} words, max {PROMO_MAX_CHARS} chars) for a restaurant customer. "
        f"Customer phone: {payload.phone}. "
        f"Recent favorite dishes: {', '.join(top_dishes)}. "
        "Tone: friendly, direct, plain ASCII only, no emojis, include a clear call to action."
    )

    client = _get_openai_client()
    try:
        completion = client.chat.completions.create(
            model=PROMO_MODEL,
            messages=[
                {"role": "system", "content": "You write concise restaurant marketing SMS copy."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_completion_tokens=PROMO_MAX_TOKENS,
        )
        generated_raw = completion.choices[0].message.content or ""
        generated = _normalize_sms_text(
            _rewrite_sms_to_word_limit(client=client, message=generated_raw)
        )
    except Exception as exc:
        if _is_quota_error(exc):
            generated = _normalize_sms_text(_build_fallback_sms(top_dishes))
        else:
            _raise_openai_unavailable(exc)

    return MarketingPreviewResponse(
        phone=payload.phone,
        order_count=order_count,
        top_dishes=top_dishes,
        generated_message=generated,
    )


@router.post("/marketing/send", response_model=MarketingSendResponse)
def marketing_send(
    payload: MarketingSendRequest,
    session: Session = Depends(get_session),
):
    preview = marketing_preview(MarketingPreviewRequest(phone=payload.phone), session)

    _send_sms_via_twilio(to_phone=payload.phone, message=preview.generated_message)

    return MarketingSendResponse(
        phone=preview.phone,
        sent=True,
        provider="twilio",
        generated_message=preview.generated_message,
    )