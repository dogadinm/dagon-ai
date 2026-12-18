import json
import logging
from collections.abc import AsyncIterator

import httpx

from backend.llm.errors import LLMError, ProviderUnavailableError
from backend.llm.providers.base import LLMProvider
from backend.llm.types import LLMRequest, LLMResponse, LLMStreamEvent, TokenUsage

logger = logging.getLogger(__name__)


class OpenAICompatibleProvider(LLMProvider):
    """llama.cpp (llama-server), vLLM, Ollama and any API that speaks OpenAI /v1/chat/completions."""

    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = 300):
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._base_url = base_url
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers=headers,
            timeout=httpx.Timeout(timeout, connect=5),
        )

    @staticmethod
    def _payload(request: LLMRequest, stream: bool) -> dict:
        payload = {
            "model": request.model,
            "messages": [m.model_dump() for m in request.messages],
            "stream": stream,
        }
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens
        if stream:
            payload["stream_options"] = {"include_usage": True}
        return payload

    @staticmethod
    def _usage(data: dict | None) -> TokenUsage | None:
        if not data:
            return None
        return TokenUsage(
            prompt_tokens=data.get("prompt_tokens", 0),
            completion_tokens=data.get("completion_tokens", 0),
        )

    async def generate(self, request: LLMRequest) -> LLMResponse:
        try:
            response = await self._client.post("chat/completions", json=self._payload(request, stream=False))
        except httpx.TransportError as e:
            raise ProviderUnavailableError(f"Inference server {self._base_url} is unavailable: {e!r}") from e
        if response.is_error:
            raise LLMError(f"Inference server error {response.status_code}: {response.text}")

        data = response.json()
        choice = data["choices"][0]
        message = choice["message"]
        return LLMResponse(
            content=message.get("content") or "",
            reasoning=message.get("reasoning_content"),
            usage=self._usage(data.get("usage")),
            finish_reason=choice.get("finish_reason"),
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[LLMStreamEvent]:
        finish_reason = None
        try:
            async with self._client.stream("POST", "chat/completions", json=self._payload(request, stream=True)) as response:
                if response.is_error:
                    await response.aread()
                    raise LLMError(f"Inference server error {response.status_code}: {response.text}")

                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break

                    try:
                        chunk = json.loads(data)
                    except json.JSONDecodeError as e:
                        raise LLMError(f"Invalid chunk from inference server: {data[:200]}") from e
                    if chunk.get("usage"):
                        yield LLMStreamEvent(type="usage", usage=self._usage(chunk["usage"]))
                    if not chunk.get("choices"):
                        continue

                    choice = chunk["choices"][0]
                    delta = choice.get("delta") or {}
                    if delta.get("reasoning_content"):
                        yield LLMStreamEvent(type="reasoning", text=delta["reasoning_content"])
                    if delta.get("content"):
                        yield LLMStreamEvent(type="text", text=delta["content"])
                    if choice.get("finish_reason"):
                        finish_reason = choice["finish_reason"]
        except httpx.TransportError as e:
            raise ProviderUnavailableError(f"Inference server {self._base_url} is unavailable: {e!r}") from e

        yield LLMStreamEvent(type="done", finish_reason=finish_reason)

    async def health(self) -> bool:
        try:
            response = await self._client.get("models", timeout=3)
            return response.is_success
        except httpx.TransportError:
            return False

    async def close(self) -> None:
        await self._client.aclose()
