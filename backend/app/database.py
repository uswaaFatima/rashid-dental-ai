import datetime
import uuid

from sqlalchemy import Column, String, DateTime, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Appointment(Base):
    """
    Stores only what's needed to book a slot. No medical/health details are
    stored here on purpose — see safety_rules.md (avoid unnecessary personal
    data) and the appointment schema for what's actually collected.
    """

    __tablename__ = "appointments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    service_requested = Column(String, nullable=False)
    preferred_date = Column(String, nullable=False)
    preferred_time = Column(String, nullable=True)
    preferred_dentist = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending | confirmed | cancelled
    session_id = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
