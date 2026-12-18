import asyncio
from collections.abc import AsyncIterator

from backend.llm.providers.base import LLMProvider
from backend.llm.providers.openai_compatible import OpenAICompatibleProvider
from backend.llm.registry import ModelRegistry
from backend.llm.types import LLMMessage, LLMRequest, LLMResponse, LLMStreamEvent

PROVIDER_TYPES: dict[str, type[LLMProvider]] = {
    "openai_compatible": OpenAICompatibleProvider,
}


class LLMGateway:
    """Single entry point: resolves model_id to a provider and builds the LLMRequest."""

    def __init__(self, registry: ModelRegistry):
        self._registry = registry
        self._providers: dict[str, LLMProvider] = {}
        for name, cfg in registry.providers.items():
            if cfg.type not in PROVIDER_TYPES:
                raise ValueError(f"Unknown provider type '{cfg.type}' for provider '{name}'")
            self._providers[name] = PROVIDER_TYPES[cfg.type](cfg.base_url, cfg.api_key)

    def _resolve(self, model_id: str, messages: list[LLMMessage], **params) -> tuple[LLMProvider, LLMRequest]:
        model = self._registry.get(model_id)
        request = LLMRequest(model=model.model, messages=messages, **params)
        return self._providers[model.provider], request

    async def generate(self, model_id: str, messages: list[LLMMessage], **params) -> LLMResponse:
        provider, request = self._resolve(model_id, messages, **params)
        return await provider.generate(request)

    def stream(self, model_id: str, messages: list[LLMMessage], **params) -> AsyncIterator[LLMStreamEvent]:
        provider, request = self._resolve(model_id, messages, **params)
        return provider.stream(request)

    async def health(self) -> dict[str, bool]:
        names = list(self._providers)
        results = await asyncio.gather(*(self._providers[name].health() for name in names))
        return dict(zip(names, results))

    async def close(self) -> None:
        for provider in self._providers.values():
            await provider.close()
