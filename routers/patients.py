from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_database_session
from models.patient import Patient
from models.user import User
from schemas.patient import PatientCreate, PatientUpdate, PatientResponse, PatientDetailResponse
from auth.dependencies import get_current_user

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("")
def get_all_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    patients = database_session.query(Patient).offset(skip).limit(limit).all()
    total_patients = database_session.query(Patient).count()

    return {
        "status": "success",
        "message": "Patients retrieved successfully",
        "data": {
            "patients": [PatientResponse.model_validate(patient).model_dump() for patient in patients],
            "total": total_patients,
            "skip": skip,
            "limit": limit,
        },
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_patient(
    patient_data: PatientCreate,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    existing_patient_with_nik = database_session.query(Patient).filter(Patient.nik == patient_data.nik).first()
    if existing_patient_with_nik:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Patient with this NIK is already registered",
        )

    new_patient = Patient(
        nik=patient_data.nik,
        full_name=patient_data.full_name,
        date_of_birth=patient_data.date_of_birth,
        gender=patient_data.gender,
        phone=patient_data.phone,
        address=patient_data.address,
    )

    database_session.add(new_patient)
    database_session.commit()
    database_session.refresh(new_patient)

    return {
        "status": "success",
        "message": "Patient created successfully",
        "data": PatientResponse.model_validate(new_patient).model_dump(),
    }


@router.get("/{patient_id}")
def get_patient_by_id(
    patient_id: str,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    found_patient = database_session.query(Patient).filter(Patient.id == patient_id).first()
    if not found_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    return {
        "status": "success",
        "message": "Patient retrieved successfully",
        "data": PatientDetailResponse.model_validate(found_patient).model_dump(),
    }


@router.put("/{patient_id}")
def update_patient(
    patient_id: str,
    patient_data: PatientUpdate,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    found_patient = database_session.query(Patient).filter(Patient.id == patient_id).first()
    if not found_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    update_fields = patient_data.model_dump(exclude_unset=True)

    if "nik" in update_fields:
        existing_patient_with_nik = (
            database_session.query(Patient)
            .filter(Patient.nik == update_fields["nik"], Patient.id != patient_id)
            .first()
        )
        if existing_patient_with_nik:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Patient with this NIK is already registered",
            )

    for field_name, field_value in update_fields.items():
        setattr(found_patient, field_name, field_value)

    database_session.commit()
    database_session.refresh(found_patient)

    return {
        "status": "success",
        "message": "Patient updated successfully",
        "data": PatientResponse.model_validate(found_patient).model_dump(),
    }


@router.delete("/{patient_id}", status_code=status.HTTP_200_OK)
def delete_patient(
    patient_id: str,
    database_session: Session = Depends(get_database_session),
    current_user: User = Depends(get_current_user),
):
    found_patient = database_session.query(Patient).filter(Patient.id == patient_id).first()
    if not found_patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    database_session.delete(found_patient)
    database_session.commit()

    return {
        "status": "success",
        "message": "Patient deleted successfully",
        "data": None,
    }
