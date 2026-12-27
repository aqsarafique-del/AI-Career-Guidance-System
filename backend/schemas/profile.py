from datetime import datetime
from typing import List, Optional
import json

from pydantic import BaseModel, Field, model_validator


class StudentProfileCreate(BaseModel):
    education_level: Optional[str] = None
    academic_subjects: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    knowledge: List[str] = Field(default_factory=list)
    abilities: List[str] = Field(default_factory=list)
    work_styles: List[str] = Field(default_factory=list)
    preferred_source: Optional[str] = None


class StudentProfileUpdate(StudentProfileCreate):
    pass


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    education_level: Optional[str] = None
    academic_subjects: List[str] = []
    interests: List[str] = []
    skills: List[str] = []
    knowledge: List[str] = []
    abilities: List[str] = []
    work_styles: List[str] = []
    preferred_source: Optional[str] = None
    updated_at: datetime

    model_config = {"from_attributes": True}

    @model_validator(mode="before")
    @classmethod
    def _parse_lists(cls, data):
        if hasattr(data, "__dict__") and not isinstance(data, dict):
            data = {k: getattr(data, k, None) for k in ("id", "user_id", "education_level", "academic_subjects", "interests", "skills", "knowledge", "abilities", "work_styles", "preferred_source", "updated_at")}
        if isinstance(data, dict):
            for f in ("academic_subjects", "interests", "skills", "knowledge", "abilities", "work_styles"):
                v = data.get(f)
                if isinstance(v, str):
                    try:
                        data[f] = json.loads(v)
                    except Exception:
                        data[f] = []
        return data
PYEOF_PLACEHOLDER = None