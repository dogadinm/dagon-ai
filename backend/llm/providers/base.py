from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from backend.llm.types import LLMRequest, LLMResponse, LLMStreamEvent


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse: ...

    @abstractmethod
    def stream(self, request: LLMRequest) -> AsyncIterator[LLMStreamEvent]: ...

    @abstractmethod
    async def health(self) -> bool: ...

    async def close(self) -> None:
        pass
