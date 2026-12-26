import asyncio
import json
import logging

from contextlib import suppress

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials

from pydantic import BaseModel, Field

from app.database import SessionLocal
from app.models import User
from app.utils.auth import bearer_scheme
from app.utils.security import decode_access_token
from app.agent.genie import run_genie


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["Genie"]
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@router.post("/chat")
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = credentials.credentials

    user_id = decode_access_token(token)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    with SessionLocal() as db:

        if db.get(User, user_id) is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

    queue = asyncio.Queue()

    async def emit(event):
        await queue.put(event)

    async def agent_task():

        try:

            result = await run_genie(
                request.message,
                token,
                emit=emit
            )

            await emit({
                "type": "response",
                **result
            })

        except Exception:

            logger.exception("Genie request failed")

            await emit({
                "type": "error",
                "message": (
                    "Genie encountered an error. "
                    "Check your cart or orders before retrying."
                )
            })

        finally:

            await queue.put(None)

    async def event_stream():

        task = asyncio.create_task(agent_task())

        try:

            yield json.dumps({
                "type": "thinking"
            }) + "\n"

            while True:

                event = await queue.get()

                if event is None:
                    break

                yield json.dumps(
                    event,
                    ensure_ascii=False
                ) + "\n"

        finally:

            if not task.done():

                task.cancel()

                with suppress(asyncio.CancelledError):
                    await task

    return StreamingResponse(
        event_stream(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )