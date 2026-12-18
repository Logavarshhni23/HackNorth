from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


VALID_DEPARTMENTS = ("Water", "Roads", "Electricity", "Sanitation", "Health", "Police")
VALID_URGENCIES = ("Critical", "High", "Medium", "Low")
VALID_STATUSES = ("Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected")


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    department: Optional[str] = None

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class PetitionCreate(BaseModel):
    text: str = Field(min_length=10, max_length=5000, description="Citizen grievance text")
    language_hint: Optional[str] = Field(default=None, max_length=32)
    location: str = Field(default="", max_length=255)
    ward: Optional[str] = Field(default=None, max_length=80)
    city: Optional[str] = Field(default=None, max_length=80)
    lat: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    lng: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    citizen_name: Optional[str] = Field(default=None, max_length=120)
    citizen_contact: Optional[str] = Field(default=None, max_length=150)
    duplicate_threshold: Optional[float] = Field(default=None, ge=0.40, le=0.99)

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 10:
            raise ValueError("Complaint text must contain at least 10 non-whitespace characters.")
        return stripped


class DuplicateMatchOut(BaseModel):
    petition_id: str
    summary: str
    location: str
    department: str
    status: str
    raw_similarity: float
    adjusted_score: float
    same_location: bool
    same_department: bool


class ActionHistoryOut(BaseModel):
    id: int
    actor_email: str
    actor_role: str
    action_type: str
    old_value: Optional[str]
    new_value: Optional[str]
    note: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationOut(BaseModel):
    id: int
    channel: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PetitionCitizenTrackOut(BaseModel):
    petition_id: str
    original_text: str
    detected_language: str
    language_name: str
    language_confidence: float
    is_supported_language: bool
    location: str
    predicted_department: str
    department_confidence: float
    assigned_department: str
    predicted_urgency: str
    final_urgency: str
    urgency_reason: str
    summary: str
    status: str
    assigned_officer: Optional[str]
    needs_human_review: bool
    review_reasons: list[str]
    model_mode: str
    duplicates: list[DuplicateMatchOut]
    actions: list[ActionHistoryOut]
    notifications: list[NotificationOut]
    created_at: datetime
    updated_at: datetime


class PetitionListItemOut(BaseModel):
    petition_id: str
    summary: str
    location: str
    detected_language: str
    language_name: str
    predicted_department: str
    department_confidence: float
    assigned_department: str
    predicted_urgency: str
    final_urgency: str
    status: str
    needs_human_review: bool
    duplicate_count: int
    assigned_officer: Optional[str]
    created_at: datetime


class PetitionListResponse(BaseModel):
    items: list[PetitionListItemOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class PetitionDetailOut(PetitionCitizenTrackOut):
    cleaned_text: str
    department_probabilities: dict[str, float]
    urgency_confidence: float
    citizen_name: Optional[str]
    citizen_contact: Optional[str]
    duplicate_of_id: Optional[str]
    lat: Optional[float]
    lng: Optional[float]


class TriageUpdate(BaseModel):
    assigned_department: Optional[Literal["Water", "Roads", "Electricity", "Sanitation", "Health", "Police"]] = None
    final_urgency: Optional[Literal["Critical", "High", "Medium", "Low"]] = None
    assigned_officer: Optional[str] = Field(default=None, max_length=120)
    duplicate_of_id: Optional[str] = Field(default=None, max_length=32)
    mark_reviewed: bool = True
    note: Optional[str] = Field(default=None, max_length=1000)


class StatusUpdate(BaseModel):
    status: Literal["Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected"]
    note: Optional[str] = Field(default=None, max_length=1000)
