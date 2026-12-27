import json
import os
from typing import Dict, List

from sqlalchemy.orm import Session

from backend.auth.security import hash_password
from backend.models.user import User
from backend.models.recommendation_history import RecommendationHistory


def create_admin_from_env(db: Session) -> bool:
    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")
    if not email or not password:
        return False
    if db.query(User).filter(User.email == email).first():
        return False
    admin = User(name="Administrator", email=email, hashed_password=hash_password(password), role="admin")
    db.add(admin)
    db.commit()
    return True


def _results_from_history(result_data: str) -> List[dict]:
    try:
        data = json.loads(result_data or "{}")
    except (json.JSONDecodeError, TypeError):
        return []
    results = data.get("results") or data.get("result", {}).get("results")
    return results if isinstance(results, list) else []


def top_careers(db: Session, limit: int = 20) -> List[Dict]:
    counts: Dict[str, int] = {}
    titles: Dict[str, str] = {}
    for h in db.query(RecommendationHistory).all():
        for r in _results_from_history(h.result_data):
            cid = r.get("career_id") or (r.get("result") or {}).get("career_id")
            if cid:
                counts[cid] = counts.get(cid, 0) + 1
                titles[cid] = r.get("career_title") or (r.get("result") or {}).get("career_title") or cid
    return [{"career_id": k, "career_title": titles.get(k, k), "recommendation_count": v} for k, v in sorted(counts.items(), key=lambda x: -x[1])[:limit]]


def activity_counts(db: Session) -> List[Dict]:
    return [{"date": str(h.created_at.date()), "recommendations": 1} for h in db.query(RecommendationHistory).order_by(RecommendationHistory.created_at).all()]
