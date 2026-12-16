from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.exc import IntegrityError

from database.models import HL7Message, Patient, Encounter
from hl7_to_fhir.parser import parse_hl7
from hl7_to_fhir.transform import transform_to_fhir


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def ack(code, control_id, text=""):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return (
        f"MSH|^~\\&|FHIR_GATEWAY|UST|{control_id or 'UNKNOWN'}|HOSPITAL|"
        f"{timestamp}||ACK|ACK{uuid4().hex[:8]}|P|2.5.1\r"
        f"MSA|{code}|{control_id or 'UNKNOWN'}|{text}\r"
    )


def get_message_identity(raw):
    """Read MSH-3, MSH-9 and MSH-10 before full message parsing."""
    first_segment = next(
        (line for line in raw.replace("\n", "\r").split("\r") if line.strip()),
        "",
    )
    fields = first_segment.split("|")
    sender = fields[2].strip() if len(fields) > 2 else ""
    message_type = fields[8].strip() if len(fields) > 8 else "UNKNOWN"
    control_id = fields[9].strip() if len(fields) > 9 else ""
    return sender, control_id, message_type


def save_patient(session, resource):
    patient = session.get(Patient, resource["id"])
    if patient is None:
        patient = Patient(id=resource["id"])
        session.add(patient)

    patient.identifier = resource.get("identifier", [{}])[0].get("value")
    patient.family = resource.get("name", [{}])[0].get("family")
    given_names = resource.get("name", [{}])[0].get("given", [])
    patient.given = " ".join(given_names)
    birth_date = resource.get("birthDate")
    patient.birth_date = datetime.strptime(birth_date, "%Y-%m-%d").date() if birth_date else None
    patient.resource = resource


def save_encounter(session, resource, patient_id):
    encounter = session.get(Encounter, resource["id"])
    if encounter is None:
        encounter = Encounter(id=resource["id"])
        session.add(encounter)

    period = resource.get("period", {})
    encounter.patient_id = patient_id
    encounter.status = resource["status"]
    encounter.class_ = resource.get("class", {}).get("code")
    encounter.period_start = (
        datetime.fromisoformat(period["start"].replace("Z", "+00:00")).replace(tzinfo=None)
        if period.get("start") else None
    )
    encounter.period_end = (
        datetime.fromisoformat(period["end"].replace("Z", "+00:00")).replace(tzinfo=None)
        if period.get("end") else None
    )
    encounter.location = resource.get("location", [{}])[0].get("location", {}).get("display")
    encounter.resource = resource


def process_message(session, raw):
    # Step 1: identify the sender and message control ID.
    sender, control_id, message_type = get_message_identity(raw)
    if not sender:
        sender = "UNKNOWN"
    if not control_id:
        control_id = str(uuid4())

    # Step 2: check the UNIQUE(sending_app, control_id) key before processing.
    existing = session.query(HL7Message).filter_by(
        sending_app=sender, control_id=control_id
    ).first()
    if existing:
        # Do not change the stored message status. Report the duplicate to the caller.
        return ack("AA", control_id, "Duplicate message"), existing, "duplicate"

    # Step 3: a new message is first recorded as received.
    message = HL7Message(
        message_id=str(uuid4()),
        sending_app=sender,
        control_id=control_id,
        message_type=message_type or "UNKNOWN",
        raw=raw,
        status="received",
        error=None,
        received_at=utcnow(),
        processed_at=None,
    )
    session.add(message)
    try:
        session.commit()
    except IntegrityError:
        # Handles two identical messages arriving at almost the same time.
        session.rollback()
        existing = session.query(HL7Message).filter_by(
            sending_app=sender, control_id=control_id
        ).first()
        if existing:
            # Another request inserted the same sender/control ID concurrently.
            # Leave the existing row unchanged and report the duplicate.
            return ack("AA", control_id, "Duplicate message"), existing, "duplicate"
        raise

    # Step 4: parse, transform, and save the FHIR resources.
    try:
        parsed = parse_hl7(raw)
        resources = transform_to_fhir(parsed)
        patient_resource = resources["Patient"]
        encounter_resource = resources["Encounter"]

        save_patient(session, patient_resource)
        session.flush()  # Patient must exist before its Encounter is saved.
        save_encounter(session, encounter_resource, patient_resource["id"])

        # The required hl7_message statuses are only received and failed.
        # A successful message remains recorded as received.
        message.status = "received"
        message.error = None
        message.processed_at = utcnow()
        session.commit()
        return ack("AA", control_id), message, "transformed"

    except Exception as exc:
        # Roll back resource changes, then record the failure on the original message row.
        session.rollback()
        failed_message = session.query(HL7Message).filter_by(
            sending_app=sender, control_id=control_id
        ).first()
        if failed_message:
            failed_message.status = "failed"
            failed_message.error = str(exc)
            failed_message.processed_at = utcnow()
            session.commit()
        return ack("AE", control_id, str(exc)), failed_message, "failed"
