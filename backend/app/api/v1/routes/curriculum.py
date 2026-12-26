from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.learners.models import CurriculumVersion

router = APIRouter()


@router.get("/classes")
def classes(db: Session = Depends(get_db)) -> dict[str, object]:
    curriculum = db.scalar(
        select(CurriculumVersion).where(CurriculumVersion.status == "draft_unreviewed").limit(1)
    )
    return {"classes": ["P4", "P5", "P6"], "curriculum": curriculum.name if curriculum else None}
