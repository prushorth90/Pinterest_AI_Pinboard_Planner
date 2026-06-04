from __future__ import annotations

from openai import OpenAI

from .settings import settings


def embed_text(text: str) -> list[float] | None:
    if not settings.openai_api_key:
        return None

    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.embeddings.create(model=settings.openai_embedding_model, input=text)
    return list(resp.data[0].embedding)
