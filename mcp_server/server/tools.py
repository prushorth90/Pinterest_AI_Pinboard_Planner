from __future__ import annotations

import uuid
from typing import Any

from openai import OpenAI
from sqlalchemy import text

from mcp_server.server.db import SessionLocal, engine
from mcp_server.server.models import Board, BoardPin, Pin
from mcp_server.server.settings import settings


_client: OpenAI | None = None


def _openai_client() -> OpenAI | None:
    global _client
    if not settings.openai_api_key:
        return None
    if _client is None:
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def _embed(text_in: str) -> list[float] | None:
    client = _openai_client()
    if client is None:
        return None
    resp = client.embeddings.create(model=settings.openai_embedding_model, input=text_in)
    if not resp.data:
        return None
    return list(resp.data[0].embedding)


def init_db() -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))


def search_pins(query: str, limit: int = 20) -> dict[str, Any]:
    init_db()

    query_embedding = _embed(query)

    with SessionLocal() as db:
        if query_embedding is not None:
            pins = (
                db.query(Pin)
                .filter(Pin.embedding.is_not(None))
                .order_by(Pin.embedding.l2_distance(query_embedding))
                .limit(limit)
                .all()
            )
        else:
            like = f"%{query}%"
            pins = (
                db.query(Pin)
                .filter((Pin.title.ilike(like)) | (Pin.description.ilike(like)) | (Pin.category.ilike(like)))
                .limit(limit)
                .all()
            )

        return {
            "pins": [
                {
                    "id": str(p.id),
                    "title": p.title,
                    "description": p.description,
                    "category": p.category,
                    "tags": p.tags,
                    "image_url": p.image_url,
                }
                for p in pins
            ]
        }


def get_pin_by_id(pin_id: str) -> dict[str, Any]:
    with SessionLocal() as db:
        pin_uuid = uuid.UUID(pin_id)
        p = db.query(Pin).filter(Pin.id == pin_uuid).first()
        if not p:
            return {"error": "not_found"}
        return {
            "id": str(p.id),
            "title": p.title,
            "description": p.description,
            "category": p.category,
            "tags": p.tags,
            "image_url": p.image_url,
        }


def create_board(name: str, description: str | None = None) -> dict[str, Any]:
    with SessionLocal() as db:
        board = Board(id=uuid.uuid4(), name=name, description=description, created_at=__import__("datetime").datetime.utcnow())
        db.add(board)
        db.commit()
        return {"id": str(board.id), "name": board.name}


def move_pin_to_board(pin_id: str, board_id: str) -> dict[str, Any]:
    with SessionLocal() as db:
        pid = uuid.UUID(pin_id)
        bid = uuid.UUID(board_id)

        exists = db.query(BoardPin).filter(BoardPin.pin_id == pid, BoardPin.board_id == bid).first()
        if exists:
            return {"board_id": board_id, "pin_id": pin_id, "status": "already_present"}

        bp = BoardPin(id=uuid.uuid4(), pin_id=pid, board_id=bid, position=None, created_at=__import__("datetime").datetime.utcnow())
        db.add(bp)
        db.commit()
        return {"board_id": board_id, "pin_id": pin_id, "status": "moved"}


def recommend_similar_pins(pin_id: str, limit: int = 10) -> dict[str, Any]:
    init_db()

    with SessionLocal() as db:
        pid = uuid.UUID(pin_id)
        pin = db.query(Pin).filter(Pin.id == pid).first()
        if not pin or pin.embedding is None:
            return {"pins": []}

        pins = (
            db.query(Pin)
            .filter(Pin.id != pid)
            .filter(Pin.embedding.is_not(None))
            .order_by(Pin.embedding.l2_distance(pin.embedding))
            .limit(limit)
            .all()
        )

        return {
            "pins": [
                {
                    "id": str(p.id),
                    "title": p.title,
                    "description": p.description,
                    "category": p.category,
                    "tags": p.tags,
                    "image_url": p.image_url,
                }
                for p in pins
            ]
        }
