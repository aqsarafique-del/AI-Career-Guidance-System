from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.database import get_db
from backend.models.profile import StudentProfile
from backend.models.user import User
from backend.schemas.profile import StudentProfileCreate, StudentProfileResponse

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _get_or_create(db, user_id):
    p = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not p:
        p = StudentProfile(user_id=user_id)
        db.add(p)
        db.commit()
        db.refresh(p)
    return p


@router.get("", response_model=StudentProfileResponse)
def get_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _get_or_create(db, user.id)


@router.put("", response_model=StudentProfileResponse)
def update_profile(data: StudentProfileCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = _get_or_create(db, user.id)
    p.education_level = data.education_level
    p.academic_subjects_list = data.academic_subjects
    p.interests_list = data.interests
    p.skills_list = data.skills
    p.knowledge_list = data.knowledge
    p.abilities_list = data.abilities
    p.work_styles_list = data.work_styles
    p.preferred_source = data.preferred_source
    db.commit()
    db.refresh(p)
    return p
PYEOF_PLACEHOLDER = None