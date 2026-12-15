
from extensions import db


class HL7Message(db.Model):
    __tablename__ = "hl7_message"

    message_id = db.Column(db.String(36), primary_key=True)
    sending_app = db.Column(db.String(100), nullable=False)
    control_id = db.Column(db.String(100), nullable=False)
    message_type = db.Column(db.String(50))
    raw = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    error = db.Column(db.Text)
    received_at = db.Column(db.DateTime, nullable=False)
    processed_at = db.Column(db.DateTime)

    __table_args__ = (
        db.UniqueConstraint("sending_app", "control_id",
                            name="uq_hl7_sender_control"),
    )


class FHIRPatient(db.Model):
    __tablename__ = "fhir_patient"

    patient_id = db.Column(db.String(36), primary_key=True)
    mrn = db.Column(db.String(100), unique=True, nullable=False)
    given_name = db.Column(db.String(100), nullable=False)
    family_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, nullable=False)


class FHIREncounter(db.Model):
    __tablename__ = "fhir_encounter"

    encounter_id = db.Column(db.String(36), primary_key=True)
    patient_id = db.Column(
        db.String(36),
        db.ForeignKey("fhir_patient.patient_id"),
        nullable=False
    )
    status = db.Column(db.String(30), nullable=False)
    encounter_class = db.Column(db.String(50))
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False)


class FHIRObservation(db.Model):
    __tablename__ = "fhir_observation"

    observation_id = db.Column(db.String(36), primary_key=True)
    patient_id = db.Column(
        db.String(36),
        db.ForeignKey("fhir_patient.patient_id"),
        nullable=False
    )
    code = db.Column(db.String(100), nullable=False)
    display = db.Column(db.String(200))
    value = db.Column(db.Float)
    unit = db.Column(db.String(50))
    status = db.Column(db.String(30), nullable=False)
    effective_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False)


class FHIRMedicationRequest(db.Model):
    __tablename__ = "fhir_medication_request"

    medication_request_id = db.Column(db.String(36), primary_key=True)
    patient_id = db.Column(
        db.String(36),
        db.ForeignKey("fhir_patient.patient_id"),
        nullable=False
    )
    medication_name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(200))
    frequency = db.Column(db.String(100))
    status = db.Column(db.String(30), nullable=False)
    authored_on = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False)

