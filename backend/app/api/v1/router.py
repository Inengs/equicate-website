from fastapi import APIRouter

from app.api.v1.routes import auth, curriculum, learners

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(learners.router, prefix="/learners", tags=["learners"])
router.include_router(curriculum.router, prefix="/curriculum", tags=["curriculum"])
