from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Appointment, get_db
from app.models import AppointmentRequest, AppointmentResponse

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


@router.post("", response_model=AppointmentResponse)
def create_appointment(payload: AppointmentRequest, db: Session = Depends(get_db)):
    appointment = Appointment(
        patient_name=payload.patient_name,
        phone_number=payload.phone_number,
        service_requested=payload.service_requested,
        preferred_date=payload.preferred_date,
        preferred_time=payload.preferred_time,
        preferred_dentist=payload.preferred_dentist,
        status="pending",
        session_id=payload.session_id,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    return AppointmentResponse(
        id=appointment.id,
        status=appointment.status,
        message=(
            "Your appointment request has been received. Clinic staff will "
            "contact you to confirm the exact time."
        ),
    )


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment_status(
    appointment_id: str, session_id: str, db: Session = Depends(get_db)
):
    """
    Requires the session_id that created the appointment, so one patient's
    session cannot look up another patient's appointment by guessing IDs.
    """
    appointment = (
        db.query(Appointment)
        .filter(Appointment.id == appointment_id, Appointment.session_id == session_id)
        .first()
    )
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    return AppointmentResponse(
        id=appointment.id,
        status=appointment.status,
        message=f"Appointment status: {appointment.status}",
    )
