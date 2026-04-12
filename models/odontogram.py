import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base


class Odontogram(Base):
    __tablename__ = "odontograms"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id = Column(String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    examination_date = Column(Date, nullable=False)
    chief_complaint = Column(Text, nullable=False)
    tooth_conditions = Column(JSON, nullable=False)
    dentist_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    patient = relationship("Patient", back_populates="odontograms")
