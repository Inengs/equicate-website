from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LearnerCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=48)
    class_level: str = Field(pattern="^P[456]$")


class LearnerUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=48)
    class_level: str | None = Field(default=None, pattern="^P[456]$")


class LearnerView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    display_name: str
    class_level: str
    curriculum_version_id: UUID
    status: str
    created_at: datetime


class ConsentCreate(BaseModel):
    consent_scope: str = Field(default="learning_and_progress", pattern="^[a-z_]{3,80}$")


class ConsentView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    notice_version: str
    consent_scope: str
    granted_at: datetime
    withdrawn_at: datetime | None
