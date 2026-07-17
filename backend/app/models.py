import re
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1, max_length=1000)

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message cannot be empty")
        return v


class SourceRef(BaseModel):
    source_file: str
    heading: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    sources: list[SourceRef] = []
    suggested_questions: list[str] = []
    is_safety_override: bool = False


class AppointmentRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    patient_name: str = Field(..., min_length=2, max_length=100)
    phone_number: str = Field(..., min_length=7, max_length=20)
    service_requested: str = Field(..., min_length=2, max_length=200)
    preferred_date: str = Field(..., min_length=2, max_length=50)
    preferred_time: str | None = Field(default=None, max_length=50)
    preferred_dentist: str | None = Field(default=None, max_length=100)

    @field_validator("patient_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r"^[A-Za-z\u0600-\u06FF\s.'-]+$", v):
            raise ValueError("Name contains invalid characters")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r"^[0-9+\-\s]+$", v):
            raise ValueError("Phone number contains invalid characters")
        digits = re.sub(r"\D", "", v)
        if len(digits) < 7:
            raise ValueError("Phone number is too short")
        return v


class AppointmentResponse(BaseModel):
    id: str
    status: str
    message: str
