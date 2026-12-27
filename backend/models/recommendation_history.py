import json
from datetime import datetime

from sqlalchemy import Column, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from backend.database import Base


class RecommendationHistory(Base):
    __tablename__ = "recommendation_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    result_data = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="recommendation_history")

    @property
    def result(self):
        try:
            return json.loads(self.result_data or "{}")
        except (json.JSONDecodeError, TypeError):
            return {}

    @result.setter
    def result(self, value):
        self.result_data = json.dumps(value or {})
PYEOF_PLACEHOLDER = None