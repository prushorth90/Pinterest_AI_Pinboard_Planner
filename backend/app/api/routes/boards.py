from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db import get_db
from backend.app.models import Board, BoardPin, Pin
from backend.app.schemas import BoardCreate, BoardDetail, BoardOut, PinOut

router = APIRouter()


@router.post("", response_model=BoardOut)
def create_board(payload: BoardCreate, db: Session = Depends(get_db)):
    board = Board(name=payload.name, description=payload.description)
    db.add(board)
    db.commit()
    db.refresh(board)
    return BoardOut(id=board.id, name=board.name, description=board.description, created_at=board.created_at)


@router.get("", response_model=list[BoardOut])
def list_boards(db: Session = Depends(get_db)):
    boards = db.query(Board).order_by(Board.created_at.desc()).all()
    return [BoardOut(id=b.id, name=b.name, description=b.description, created_at=b.created_at) for b in boards]


@router.get("/{board_id}", response_model=BoardDetail)
def get_board(board_id: str, db: Session = Depends(get_db)):
    try:
        board_uuid = uuid.UUID(board_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid board_id") from e

    board = db.query(Board).filter(Board.id == board_uuid).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    pins = (
        db.query(Pin)
        .join(BoardPin, BoardPin.pin_id == Pin.id)
        .filter(BoardPin.board_id == board_uuid)
        .order_by(BoardPin.created_at.desc())
        .all()
    )

    return BoardDetail(
        id=board.id,
        name=board.name,
        description=board.description,
        created_at=board.created_at,
        pins=[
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
        ],
    )
