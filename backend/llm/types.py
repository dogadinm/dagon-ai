from typing import Literal

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant"]


class LLMMessage(BaseModel):
    role: Role
    content: str


class LLMRequest(BaseModel):
    model: str  # provider-side model name, not the id from models.yaml
    messages: list[LLMMessage]
    temperature: float | None = None
    max_tokens: int | None = None


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0


class LLMResponse(BaseModel):
    content: str
    reasoning: str | None = None
    usage: TokenUsage | None = None
    finish_reason: str | None = None


class LLMStreamEvent(BaseModel):
    type: Literal["text", "reasoning", "usage", "done", "error"]
    text: str | None = None
    usage: TokenUsage | None = None
    finish_reason: str | None = None


class ModelCapabilities(BaseModel):
    chat: bool = True
    streaming: bool = True
    tools: bool = False
    vision: bool = False
    reasoning: bool = False


class ProviderConfig(BaseModel):
    type: str
    base_url: str
    api_key: str | None = None


class ModelConfig(BaseModel):
    id: str
    name: str
    provider: str
    model: str
    context_window: int
    capabilities: ModelCapabilities = Field(default_factory=ModelCapabilities)
