from pydantic import BaseModel

from backend.llm.types import LLMMessage


class ChatRequest(BaseModel):
    model: str
    messages: list[LLMMessage]
    stream: bool = True
    temperature: float | None = None
    max_tokens: int | None = None
