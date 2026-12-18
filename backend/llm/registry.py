from pathlib import Path

import yaml

from backend.llm.errors import ModelNotFoundError
from backend.llm.types import ModelConfig, ProviderConfig


class ModelRegistry:
    def __init__(self, providers: dict[str, ProviderConfig], models: list[ModelConfig]):
        for model in models:
            if model.provider not in providers:
                raise ValueError(f"Model '{model.id}' references unknown provider '{model.provider}'")
        self.providers = providers
        self._models = {model.id: model for model in models}

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ModelRegistry":
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        providers = {name: ProviderConfig(**cfg) for name, cfg in data.get("providers", {}).items()}
        models = [ModelConfig(**cfg) for cfg in data.get("models", [])]
        return cls(providers, models)

    def get(self, model_id: str) -> ModelConfig:
        if model_id not in self._models:
            raise ModelNotFoundError(f"Model not found: {model_id}")
        return self._models[model_id]

    def all(self) -> list[ModelConfig]:
        return list(self._models.values())
