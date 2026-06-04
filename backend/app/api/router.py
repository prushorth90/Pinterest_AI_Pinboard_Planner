from fastapi import APIRouter

from backend.app.api.routes import agent, boards, pins

router = APIRouter()

router.include_router(pins.router, prefix="/pins", tags=["pins"])
router.include_router(boards.router, prefix="/boards", tags=["boards"])
router.include_router(agent.router, prefix="/agent", tags=["agent"])
