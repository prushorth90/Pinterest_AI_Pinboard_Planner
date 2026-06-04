from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.db import get_db
from backend.app.models import Pin
from backend.app.schemas import PinCreate, PinOut
from backend.app.services.embeddings import embed_text
from backend.app.services.s3_service import upload_pin_image

router = APIRouter()


@router.post("", response_model=PinOut)
def create_pin(payload: PinCreate, db: Session = Depends(get_db)):
    pin = Pin(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        tags=payload.tags,
    )

    embedding = embed_text(f"{payload.title}\n{payload.description}\n{payload.category}\n{' '.join(payload.tags)}")
    if embedding is not None:
        pin.embedding = embedding

    db.add(pin)
    db.commit()
    db.refresh(pin)

    return PinOut(
        id=pin.id,
        title=pin.title,
        description=pin.description,
        category=pin.category,
        tags=pin.tags,
        image_url=pin.image_url,
        created_at=pin.created_at,
    )


@router.get("", response_model=list[PinOut])
def list_pins(board_id: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Pin).order_by(Pin.created_at.desc())

    if board_id:
        from backend.app.models import BoardPin

        try:
            board_uuid = uuid.UUID(board_id)
        except ValueError as e:
            raise HTTPException(status_code=400, detail="Invalid board_id") from e

        query = query.join(BoardPin, BoardPin.pin_id == Pin.id).filter(BoardPin.board_id == board_uuid)

    pins = query.all()
    return [
        PinOut(
            id=p.id,
            title=p.title,
            description=p.description,
            category=p.category,
            tags=p.tags,
            image_url=p.image_url,
            created_at=p.created_at,
        )
        for p in pins
    ]


@router.post("/{pin_id}/image", response_model=PinOut)
def upload_image(pin_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        pin_uuid = uuid.UUID(pin_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid pin_id") from e

    pin = db.query(Pin).filter(Pin.id == pin_uuid).first()
    if not pin:
        raise HTTPException(status_code=404, detail="Pin not found")

    key, public_url = upload_pin_image(pin_id=str(pin.id), filename=file.filename or "upload", body=file.file)
    pin.image_s3_key = key
    pin.image_url = public_url

    db.add(pin)
    db.commit()
    db.refresh(pin)

    return PinOut(
        id=pin.id,
        title=pin.title,
        description=pin.description,
        category=pin.category,
        tags=pin.tags,
        image_url=pin.image_url,
        created_at=pin.created_at,
    )
