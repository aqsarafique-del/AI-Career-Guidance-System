from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.database import get_db
from backend.models.profile import StudentProfile
from backend.models.recommendation_history import RecommendationHistory
from backend.models.user import User
from backend.schemas.profile import StudentProfileCreate
from backend.services.graph_service import get_graph
from ai_engine.recommendation import RecommendationProfile, recommend

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.post("")
def create_recommendations(profile: StudentProfileCreate = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    g = get_graph()
    if g is None:
        return {"results": []}
    if profile is None:
        p = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
        rp = RecommendationProfile(
            interests=p.interests_list if p else [],
            skills=p.skills_list if p else [],
            knowledge=p.knowledge_list if p else [],
            abilities=p.abilities_list if p else [],
            work_styles=p.work_styles_list if p else [],
            education_level=p.education_level if p else None,
            preferred_source=p.preferred_source if p else None,
        )
    else:
        rp = RecommendationProfile(
            interests=profile.interests,
            skills=profile.skills,
            knowledge=profile.knowledge,
            abilities=profile.abilities,
            work_styles=profile.work_styles,
            education_level=profile.education_level,
            preferred_source=profile.preferred_source,
        )
    report = recommend(g, rp)
    data = report.to_dict()
    hist = RecommendationHistory(user_id=user.id)
    hist.result = data
    db.add(hist)
    db.commit()
    return data


@router.get("/history")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(RecommendationHistory).filter(RecommendationHistory.user_id == user.id).order_by(RecommendationHistory.created_at.desc()).all()
    return {"items": [r.result for r in rows]}
PYEOF_PLACEHOLDER = None