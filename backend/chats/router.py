import logging
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from backend.chats.schemas import ChatRequest
from backend.llm.deps import GatewayDep
from backend.llm.errors import LLMError
from backend.llm.types import LLMResponse, LLMStreamEvent

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


def _sse(event: LLMStreamEvent) -> str:
    return f"data: {event.model_dump_json(exclude_none=True)}\n\n"


async def _event_stream(first: LLMStreamEvent, events: AsyncIterator[LLMStreamEvent]) -> AsyncIterator[str]:
    try:
        yield _sse(first)
        async for event in events:
            yield _sse(event)
    except LLMError as e:
        logger.warning(f"Stream interrupted: {e}")
        yield _sse(LLMStreamEvent(type="error", text=str(e)))
    except Exception:
        logger.exception("Unexpected error during stream")
        yield _sse(LLMStreamEvent(type="error", text="Internal error"))


@router.post("/chat", response_model=None)
async def chat(request: ChatRequest, gateway: GatewayDep) -> LLMResponse | StreamingResponse:
    logger.info(f"Chat request: model={request.model}, stream={request.stream}, messages={len(request.messages)}")
    params = request.model_dump(include={"temperature", "max_tokens"}, exclude_none=True)

    if not request.stream:
        return await gateway.generate(request.model, request.messages, **params)

    events = gateway.stream(request.model, request.messages, **params)
    first = await anext(events)
    return StreamingResponse(_event_stream(first, events), media_type="text/event-stream")
