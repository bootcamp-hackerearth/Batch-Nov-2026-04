from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class Patient(Base):
    __tablename__ = "fhir_patient"

    id = Column(String(100), primary_key=True)
    identifier = Column(String(100))
    family = Column(String(100))
    given = Column(String(100))
    birth_date = Column(Date)
    resource = Column(JSON)


class Encounter(Base):
    __tablename__ = "fhir_encounter"

    id = Column(String(100), primary_key=True)
    patient_id = Column(String(100), ForeignKey("fhir_patient.id"))
    status = Column(String(30))
    class_ = Column("class", String(20))
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    location = Column(String(100))
    resource = Column(JSON)


class HL7Message(Base):
    __tablename__ = "hl7_message"
    __table_args__ = (
        UniqueConstraint("sending_app", "control_id", name="uq_hl7_sender_control"),
    )

    message_id = Column(CHAR(36), primary_key=True)
    sending_app = Column(String(100))
    control_id = Column(String(100))
    message_type = Column(String(50))
    raw = Column(Text)
    status = Column(String(30))
    error = Column(Text)
    received_at = Column(DateTime)
    processed_at = Column(DateTime)


class OAuthClient(Base):
    __tablename__ = "oauth_client"

    client_id = Column(String(100), primary_key=True)
    secret_hash = Column(String(255))
    scopes = Column(JSON)
    active = Column(Boolean)


class AccessLog(Base):
    __tablename__ = "access_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    client_id = Column(String(100))
    method = Column(String(10))
    path = Column(String(255))
    scope_checked = Column(String(100))
    status_code = Column(Integer)
    at = Column(DateTime)
