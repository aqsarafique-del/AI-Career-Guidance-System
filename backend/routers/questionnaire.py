from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.database import get_db
from backend.models.profile import StudentProfile
from backend.models.user import User
from backend.schemas.profile import StudentProfileCreate, StudentProfileResponse

router = APIRouter(prefix="/api/questionnaire", tags=["questionnaire"])

QUESTIONNAIRE = {
    "education_levels": ["High School", "Associate", "Bachelor", "Master", "Doctorate"],
    "interests": ["Investigative", "Artistic", "Social", "Enterprising", "Conventional", "Realistic"],
    "preferred_sources": ["ONET", "ESCO", "BOTH"],
}


@router.get("")
def get_questionnaire():
    return QUESTIONNAIRE


@router.post("/submit", response_model=StudentProfileResponse)
def submit_questionnaire(data: StudentProfileCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not p:
        p = StudentProfile(user_id=user.id)
        db.add(p)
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