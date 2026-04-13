from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class OdontogramCreate(BaseModel):
    examination_date: date
    chief_complaint: str = Field(..., min_length=1)
    tooth_conditions: dict
    dentist_notes: Optional[str] = None


class OdontogramUpdate(BaseModel):
    examination_date: Optional[date] = None
    chief_complaint: Optional[str] = Field(None, min_length=1)
    tooth_conditions: Optional[dict] = None
    dentist_notes: Optional[str] = None


class OdontogramResponse(BaseModel):
    id: str
    patient_id: str
    examination_date: date
    chief_complaint: str
    tooth_conditions: dict
    dentist_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
