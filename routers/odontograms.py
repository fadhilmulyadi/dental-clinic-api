from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_database_session
from models.patient import Patient
from models.odontogram import Odontogram
from models.user import User
from schemas.odontogram import OdontogramCreate, OdontogramUpdate, OdontogramResponse
from auth.dependencies import get_current_user

router = APIRouter(prefix="/patients/{patient_id}/odontograms", tags=["Odontograms"])


def find_patient_or_raise(patient_id: str, database_session: Session) -> Patient:
    found_patient = database_session.query(Patient).filter(Patient.id == patient_id).first()
    if not found_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return found_patient


@router.get("")
def get_all_odontograms(
    patient_id: str,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    find_patient_or_raise(patient_id, database_session)

    odontograms = (
        database_session.query(Odontogram)
        .filter(Odontogram.patient_id == patient_id)
        .order_by(Odontogram.examination_date.desc())
        .all()
    )

    return {
        "status": "success",
        "message": "Odontograms retrieved successfully",
        "data": [OdontogramResponse.model_validate(odontogram).model_dump() for odontogram in odontograms],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_odontogram(
    patient_id: str,
    odontogram_data: OdontogramCreate,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    find_patient_or_raise(patient_id, database_session)

    new_odontogram = Odontogram(
        patient_id=patient_id,
        examination_date=odontogram_data.examination_date,
        chief_complaint=odontogram_data.chief_complaint,
        tooth_conditions=odontogram_data.tooth_conditions,
        dentist_notes=odontogram_data.dentist_notes,
    )

    database_session.add(new_odontogram)
    database_session.commit()
    database_session.refresh(new_odontogram)

    return {
        "status": "success",
        "message": "Odontogram created successfully",
        "data": OdontogramResponse.model_validate(new_odontogram).model_dump(),
    }


@router.get("/{odontogram_id}")
def get_odontogram_by_id(
    patient_id: str,
    odontogram_id: str,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    find_patient_or_raise(patient_id, database_session)

    found_odontogram = (
        database_session.query(Odontogram)
        .filter(Odontogram.id == odontogram_id, Odontogram.patient_id == patient_id)
        .first()
    )

    if not found_odontogram:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Odontogram not found",
        )

    return {
        "status": "success",
        "message": "Odontogram retrieved successfully",
        "data": OdontogramResponse.model_validate(found_odontogram).model_dump(),
    }


@router.put("/{odontogram_id}")
def update_odontogram(
    patient_id: str,
    odontogram_id: str,
    odontogram_data: OdontogramUpdate,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    find_patient_or_raise(patient_id, database_session)

    found_odontogram = (
        database_session.query(Odontogram)
        .filter(Odontogram.id == odontogram_id, Odontogram.patient_id == patient_id)
        .first()
    )

    if not found_odontogram:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Odontogram not found",
        )

    update_fields = odontogram_data.model_dump(exclude_unset=True)
    for field_name, field_value in update_fields.items():
        setattr(found_odontogram, field_name, field_value)

    database_session.commit()
    database_session.refresh(found_odontogram)

    return {
        "status": "success",
        "message": "Odontogram updated successfully",
        "data": OdontogramResponse.model_validate(found_odontogram).model_dump(),
    }


@router.delete("/{odontogram_id}", status_code=status.HTTP_200_OK)
def delete_odontogram(
    patient_id: str,
    odontogram_id: str,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    find_patient_or_raise(patient_id, database_session)

    found_odontogram = (
        database_session.query(Odontogram)
        .filter(Odontogram.id == odontogram_id, Odontogram.patient_id == patient_id)
        .first()
    )

    if not found_odontogram:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Odontogram not found",
        )

    database_session.delete(found_odontogram)
    database_session.commit()

    return {
        "status": "success",
        "message": "Odontogram deleted successfully",
        "data": None,
    }
