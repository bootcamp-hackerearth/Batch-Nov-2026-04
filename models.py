from extensions import db


class HL7Message(db.Model):
    __tablename__ = "hl7_message"

    message_id = db.Column(db.Integer, primary_key=True)

    sending_app = db.Column(db.String(100))
    control_id = db.Column(db.String(100))
    message_type = db.Column(db.String(50))
    raw = db.Column(db.Text)
    status = db.Column(db.String(30))
    error = db.Column(db.Text)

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


class OAuthClient(db.Model):
    __tablename__ = "oauth_client"

    client_id = db.Column(db.String(100), primary_key=True)

    # Store a hash, never the original client secret
    secret_hash = db.Column(db.String(255), nullable=False)

    # Scopes permitted for this client
    scopes = db.Column(db.JSON, nullable=False)

    # Whether this client is allowed to authenticate
    active = db.Column(db.Boolean, default=True, nullable=False)


class AccessLog(db.Model):
    __tablename__ = "access_log"

    id = db.Column(db.BigInteger, primary_key=True)

    client_id = db.Column(
        db.String(100),
        db.ForeignKey("oauth_client.client_id"),
        nullable=True
    )

    method = db.Column(db.String(10))
    path = db.Column(db.String(255))
    scope_checked = db.Column(db.String(100))
    status_code = db.Column(db.Integer)
    at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
