from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.admin import activity_counts, create_admin_from_env, top_careers
from backend.auth.dependencies import require_role
from backend.database import get_db
from backend.models.user import User
from backend.models.profile import StudentProfile
from backend.models.recommendation_history import RecommendationHistory
from backend.services.graph_service import get_graph

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _count_careers():
    g = get_graph()
    if g is None:
        return 0
    return len([n for n in g.all_nodes() if n.type == "Career"])


@router.get("/dashboard")
def dashboard(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    return {
        "total_students": db.query(User).filter(User.role == "student").count(),
        "total_careers": _count_careers(),
        "total_recommendations": db.query(RecommendationHistory).count(),
        "recent_activity": [str(h.created_at) for h in db.query(RecommendationHistory).order_by(RecommendationHistory.created_at.desc()).limit(10)],
    }


@router.get("/students")
def students(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    total = db.query(User).filter(User.role == "student").count()
    rows = db.query(User).filter(User.role == "student").order_by(User.id).offset(skip).limit(limit).all()
    return {"items": [{"id": u.id, "name": u.name, "email": u.email, "role": u.role, "is_active": u.is_active, "created_at": u.created_at} for u in rows], "total": total, "skip": skip, "limit": limit}


@router.get("/students/{user_id}/profile")
def student_profile(user_id: int, admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.role == "student").first()
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")
    p = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    return {"user": {"id": user.id, "name": user.name, "email": user.email}, "profile": p.to_dict() if p else None, "recommendation_count": db.query(RecommendationHistory).filter(RecommendationHistory.user_id == user_id).count()}


@router.get("/recommendations")
def recommendations(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    total = db.query(RecommendationHistory).count()
    rows = db.query(RecommendationHistory).order_by(RecommendationHistory.created_at.desc()).offset(skip).limit(limit).all()
    return {"items": [{"id": h.id, "user_id": h.user_id, "created_at": h.created_at, "result": h.result} for h in rows], "total": total, "skip": skip, "limit": limit}


@router.get("/reports/top-careers")
def report_top_careers(limit: int = Query(20, ge=1, le=100), admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    return {"items": top_careers(db, limit)}


@router.get("/reports/activity")
def report_activity(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    return {"items": activity_counts(db)}


@router.get("/reports/participation")
def report_participation(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    students = db.query(User).filter(User.role == "student").count()
    with_recs = db.query(RecommendationHistory.user_id).distinct().count()
    return {"total_students": students, "students_with_recommendations": with_recs, "students_without_recommendations": max(0, students - with_recs)}


@router.get("/reports/distribution")
def report_distribution(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    scores = []
    for h in db.query(RecommendationHistory).all():
        try:
            data = __import__("json").loads(h.result_data or "{}")
            for r in data.get("results", []):
                if "score" in r:
                    scores.append(r["score"])
        except Exception:
            continue
    return {"total_scores": len(scores), "average_score": round(sum(scores) / len(scores), 4) if scores else None}
PYEOF_PLACEHOLDER = None