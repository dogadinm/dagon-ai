from fastapi import APIRouter

from backend.llm.deps import GatewayDep, RegistryDep

router = APIRouter(tags=["models"])


@router.get("/models")
async def list_models(registry: RegistryDep, gateway: GatewayDep):
    health = await gateway.health()
    return {
        "models": [
            {
                "id": model.id,
                "name": model.name,
                "context_window": model.context_window,
                "capabilities": model.capabilities,
                "available": health[model.provider],
            }
            for model in registry.all()
        ]
    }


@router.get("/health")
async def health(gateway: GatewayDep):
    return {"status": "ok", "providers": await gateway.health()}
