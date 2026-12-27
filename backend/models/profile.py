import json
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from backend.database import Base

_LIST_FIELDS = ("academic_subjects", "interests", "skills", "knowledge", "abilities", "work_styles")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    education_level = Column(String(255), nullable=True)
    academic_subjects = Column(Text, default="[]")
    interests = Column(Text, default="[]")
    skills = Column(Text, default="[]")
    knowledge = Column(Text, default="[]")
    abilities = Column(Text, default="[]")
    work_styles = Column(Text, default="[]")
    preferred_source = Column(String(50), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="profile")

    def _get_list(self, field):
        try:
            return json.loads(getattr(self, field) or "[]")
        except (json.JSONDecodeError, TypeError):
            return []

    def _set_list(self, field, value):
        setattr(self, field, json.dumps(value or []))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "education_level": self.education_level,
            "academic_subjects": self.academic_subjects_list,
            "interests": self.interests_list,
            "skills": self.skills_list,
            "knowledge": self.knowledge_list,
            "abilities": self.abilities_list,
            "work_styles": self.work_styles_list,
            "preferred_source": self.preferred_source,
            "updated_at": self.updated_at,
        }

    @property
    def academic_subjects_list(self):
        return self._get_list("academic_subjects")

    @academic_subjects_list.setter
    def academic_subjects_list(self, v):
        self._set_list("academic_subjects", v)

    @property
    def interests_list(self):
        return self._get_list("interests")

    @interests_list.setter
    def interests_list(self, v):
        self._set_list("interests", v)

    @property
    def skills_list(self):
        return self._get_list("skills")

    @skills_list.setter
    def skills_list(self, v):
        self._set_list("skills", v)

    @property
    def knowledge_list(self):
        return self._get_list("knowledge")

    @knowledge_list.setter
    def knowledge_list(self, v):
        self._set_list("knowledge", v)

    @property
    def abilities_list(self):
        return self._get_list("abilities")

    @abilities_list.setter
    def abilities_list(self, v):
        self._set_list("abilities", v)

    @property
    def work_styles_list(self):
        return self._get_list("work_styles")

    @work_styles_list.setter
    def work_styles_list(self, v):
        self._set_list("work_styles", v)
