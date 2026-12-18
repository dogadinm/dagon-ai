from typing import Annotated

from fastapi import Depends, Request

from backend.llm.gateway import LLMGateway
from backend.llm.registry import ModelRegistry


def get_registry(request: Request) -> ModelRegistry:
    return request.app.state.registry


def get_gateway(request: Request) -> LLMGateway:
    return request.app.state.gateway


RegistryDep = Annotated[ModelRegistry, Depends(get_registry)]
GatewayDep = Annotated[LLMGateway, Depends(get_gateway)]
