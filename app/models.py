
from app.extensions import db
from sqlalchemy.sql import func


class Patient(db.Model):

    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(150), nullable=False)
    mrn = db.Column(db.String(50), unique=True, nullable=False)
    gender = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(150))
    address = db.Column(db.String(255))

    created_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )

    updated_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )


class Encounter(db.Model):

    __tablename__ = "encounters"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, nullable=False)
    practitioner_id = db.Column(db.Integer)
    organization_id = db.Column(db.Integer)
    location_id = db.Column(db.Integer)
    encounter_type = db.Column(db.String(50))
    status = db.Column(db.String(30), default="planned")
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)

    created_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )


class HL7Message(db.Model):

    __tablename__ = "hl7_messages"

    id = db.Column(db.Integer, primary_key=True)
    message_type = db.Column(db.String(30))
    message_control_id = db.Column(db.String(100), unique=True)
    raw_message = db.Column(db.Text, nullable=False)
    processing_status = db.Column(db.String(30), default="pending")
    received_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )
    error_message = db.Column(db.Text)


class FHIRResource(db.Model):

    __tablename__ = "fhir_resources"

    id = db.Column(db.Integer, primary_key=True)
    resource_type = db.Column(db.String(50), nullable=False)
    resource_id = db.Column(db.String(100), nullable=False)
    hl7_message_id = db.Column(
        db.Integer,
        db.ForeignKey("hl7_messages.id")
    )
    resource_data = db.Column(db.JSON, nullable=False)
    created_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )
