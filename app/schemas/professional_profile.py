from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ProfessionalProfileUpdate(BaseModel):
    headline: str | None = Field(default=None, max_length=255)
    about: str | None = None
    profession: str | None = Field(default=None, max_length=255)
    skills: list[str] | None = None
    experience: list[dict[str, Any]] | None = None
    target_audience: str | None = None
    marketing_goals: list[str] | None = None


class ProfessionalProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    headline: str | None
    about: str | None
    profession: str | None
    skills: list[str]
    experience: list[dict[str, Any]]
    target_audience: str | None
    marketing_goals: list[str]
    created_at: datetime
    updated_at: datetime
