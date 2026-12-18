from backend.core.errors import AppError


class LLMError(AppError):
    status_code = 502


class ModelNotFoundError(LLMError):
    status_code = 404


class ProviderUnavailableError(LLMError):
    status_code = 503
