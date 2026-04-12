import uuid
import enum
from datetime import datetime, timezone

from sqlalchemy import Column, String, Date, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from database import Base


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    nik = Column(String(16), unique=True, nullable=False, index=True)
    full_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(Enum(Gender), nullable=False)
    phone = Column(String(20), nullable=False)
    address = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    odontograms = relationship("Odontogram", back_populates="patient", cascade="all, delete-orphan", lazy="selectin")
