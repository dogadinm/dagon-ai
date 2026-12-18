# Dagon AI

FastAPI gateway for local language models. Switch between configured models with the same chat API. Supports JSON replies and server-sent events (SSE).

## Run locally

Start an OpenAI-compatible model server such as llama.cpp at http://127.0.0.1:8080/v1.
Install uv and run from this directory.

```sh
uv sync --locked
uv run uvicorn backend.main:app --reload --port 8000
uv run python -m unittest discover -s tests
```

Open http://localhost:8000/docs for the interactive API. The [Dagon web client](https://github.com/dogadinm/dagon-web) runs separately.

## Choose a model

The default registry is [config/models.yaml](config/models.yaml). Copy [models.example.yaml](models.example.yaml) to config/models.local.yaml, edit the providers and models, then set MODELS_CONFIG=config/models.local.yaml in .env and restart the API. Keep credentials in the ignored local file. The base URL must include /v1. The optional inference/ package contains the original experimental Windows launcher for llama.cpp.

| Endpoint | Result |
| --- | --- |
| GET /api/health | Provider reachability |
| GET /api/models | Configured models. Availability reflects provider health, not installed weights. |
| POST /api/chat | JSON or SSE with text, reasoning, usage, error and done events |

```json
{"model":"local","messages":[{"role":"user","content":"Hello"}],"stream":true}
```

## Docker

Build with `docker build -t dagon-ai .`. Mount a registry at /app/config/models.yaml with provider addresses reachable from the container. Keep the API on a trusted network. It has no authentication.
