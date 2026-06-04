from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class PinCreate(BaseModel):
    title: str
    description: str
    category: str
    tags: list[str] = Field(default_factory=list)


class PinOut(BaseModel):
    id: UUID
    title: str
    description: str
    category: str
    tags: list[str]
    image_url: str | None
    created_at: datetime


class BoardCreate(BaseModel):
    name: str
    description: str | None = None


class BoardOut(BaseModel):
    id: UUID
    name: str
    description: str | None
    created_at: datetime


class BoardDetail(BoardOut):
    pins: list[PinOut]


class AgentChatRequest(BaseModel):
    message: str


class AgentChatResponse(BaseModel):
    message: str
    created_board_id: UUID | None = None
    moved_pin_ids: list[UUID] = Field(default_factory=list)
