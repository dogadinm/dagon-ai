import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from backend.main import app


def respond(request):
    if request.url.path == "/v1/models":
        return httpx.Response(200, json={"data": []})
    assert request.url.path == "/v1/chat/completions"
    import json
    payload = json.loads(request.content)
    assert payload["model"] == "local"
    if payload["stream"]:
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"hi"}}]}\n\ndata: [DONE]\n\n')
    return httpx.Response(200, json={"choices": [{"message": {"content": "hi"}}]})


class ChatTests(unittest.TestCase):
    def test_api(self):
        real_client = httpx.AsyncClient
        def mock_client(**kwargs):
            return real_client(transport=httpx.MockTransport(respond), **kwargs)

        with patch("backend.main.MODELS_CONFIG", "config/models.yaml"), \
             patch("backend.llm.providers.openai_compatible.httpx.AsyncClient", mock_client), \
             TestClient(app) as client:
            self.assertTrue(client.get("/api/models").json()["models"][0]["available"])
            data = {"model": "local", "messages": [{"role": "user", "content": "hello"}]}
            reply = client.post("/api/chat", json=dict(data, stream=False))
            self.assertEqual(reply.json()["content"], "hi")
            stream = client.post("/api/chat", json=dict(data, stream=True))
            self.assertIn('"text":"hi"', stream.text)
            self.assertIn('"type":"done"', stream.text)
            self.assertEqual(client.post("/api/chat", json=dict(data, model="missing")).status_code, 404)
