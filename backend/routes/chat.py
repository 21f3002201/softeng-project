import json
import os
from pathlib import Path
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from openai import AsyncOpenAI  # Updated import
import dotenv

dotenv.load_dotenv()

router = APIRouter(prefix="/chat", tags=["chat"])

# ── Load menu/restaurant data ─────────────────────────────────────────────────
_data_path = Path(__file__).parent.parent / "data.json"
try:
    with open(_data_path, "r") as f:
        _DATA = json.dumps(json.load(f))
except FileNotFoundError:
    _DATA = "{}"

# ── OpenAI client (The New Way) ───────────────────────────────────────────────
# We initialize an Async client. It automatically looks for OPENAI_API_KEY in env.
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))

SYSTEM_PROMPT = f"""You are RestroBot, a friendly and knowledgeable assistant for RestroOps — 
a restaurant management platform. You help staff with:
- Menu questions (ingredients, prices, availability)
- Order status and management
- Restaurant operations and best practices
- Answering customer queries about the menu

Be concise, warm, and professional. Use bullet points for lists.
Here is the current restaurant data: {_DATA}"""


class ChatMessage(BaseModel):
    role: str   # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    restaurant_id: str | None = None


# ── Streaming chat endpoint ───────────────────────────────────────────────────

@router.post("/stream")
async def chat_stream(payload: ChatRequest):
    # Check if key exists on the client
    if not client.api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in payload.messages[-12:]:   # keep last 12 messages for context
        messages.append({"role": msg.role, "content": msg.content})

    async def token_generator() -> AsyncGenerator[str, None]:
        try:
            # Updated to client.chat.completions.create
            stream = await client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                messages=messages,
                stream=True,
                max_completion_tokens=600,
                temperature=0.7,
            )
            async for chunk in stream:
                # In v1+, attributes are accessed directly, not as dicts
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'token': content})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            # Error handling is more generic here, but you can catch 
            # openai.AuthenticationError if specifically needed.
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(
        token_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


# ── Non-streaming fallback ────────────────────────────────────────────────────

@router.post("/message")
async def chat_message(payload: ChatRequest):
    """Non-streaming fallback for environments that don't support SSE."""
    if not client.api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in payload.messages[-12:]:
        messages.append({"role": msg.role, "content": msg.content})

    try:
        # Updated to client.chat.completions.create
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=messages,
            max_completion_tokens=600,
            temperature=0.7,
        )
        return {"reply": response.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))