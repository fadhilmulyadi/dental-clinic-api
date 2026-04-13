from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from models.patient import Gender


class PatientCreate(BaseModel):
    nik: str = Field(..., min_length=16, max_length=16)
    full_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    gender: Gender
    phone: str = Field(..., min_length=1, max_length=20)
    address: str = Field(..., min_length=1)

    @field_validator("nik")
    @classmethod
    def validate_nik_is_numeric(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("NIK must contain only digits")
        return value


class PatientUpdate(BaseModel):
    nik: Optional[str] = Field(None, min_length=16, max_length=16)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    gender: Optional[Gender] = None
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    address: Optional[str] = Field(None, min_length=1)

    @field_validator("nik")
    @classmethod
    def validate_nik_is_numeric(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and not value.isdigit():
            raise ValueError("NIK must contain only digits")
        return value


class OdontogramInPatient(BaseModel):
    id: str
    examination_date: date
    chief_complaint: str
    tooth_conditions: dict
    dentist_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PatientResponse(BaseModel):
    id: str
    nik: str
    full_name: str
    date_of_birth: date
    gender: Gender
    phone: str
    address: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PatientDetailResponse(BaseModel):
    id: str
    nik: str
    full_name: str
    date_of_birth: date
    gender: Gender
    phone: str
    address: str
    created_at: datetime
    updated_at: datetime
    odontograms: List[OdontogramInPatient] = []

    class Config:
        from_attributes = True
