from extensions import db


class HL7Message(db.Model):
    __tablename__ = "hl7_message"

    id = db.Column(db.Integer, primary_key=True)
    sending_application = db.Column(db.String(100), nullable=False)
    message_control_id = db.Column(db.String(100), nullable=False)
    message_type = db.Column(db.String(50), nullable=False)
    raw_message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="RECEIVED")
    received_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class FHIRPatient(db.Model):
    __tablename__ = "fhir_patient"

    id = db.Column(db.String(100), primary_key=True)
    identifier = db.Column(db.String(100))
    family = db.Column(db.String(100))
    given = db.Column(db.String(100))
    birth_date = db.Column(db.Date)
    resource = db.Column(db.JSON)


class FHIREncounter(db.Model):
    __tablename__ = "fhir_encounter"

    id = db.Column(db.String(100), primary_key=True)
    patient_id = db.Column(
        db.String(100),
        db.ForeignKey("fhir_patient.id")
    )
    status = db.Column(db.String(30))
    class_ = db.Column("class", db.String(10))
    period_start = db.Column(db.DateTime)
    period_end = db.Column(db.DateTime)
    location = db.Column(db.String(255))
    resource = db.Column(db.JSON)

