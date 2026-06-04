from __future__ import annotations

from openai import OpenAI

from backend.app.settings import settings


_client: OpenAI | None = None


def _get_client() -> OpenAI | None:
    global _client
    if settings.openai_api_key is None or settings.openai_api_key.strip() == "":
        return None
    if _client is None:
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def embed_text(text: str) -> list[float] | None:
    client = _get_client()
    if client is None:
        return None

    resp = client.embeddings.create(model=settings.openai_embedding_model, input=text)
    if not resp.data:
        return None
    return list(resp.data[0].embedding)
