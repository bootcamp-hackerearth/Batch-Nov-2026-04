
from datetime import datetime

from extensions import db
from models import HL7Message, FHIRPatient, FHIREncounter
from hl7_to_fhir import parser, transform


class DuplicateMessageError(Exception):
    pass


def extract_message_header(raw_message):

    raw_message = raw_message.replace("\r\n", "\r")
    raw_message = raw_message.replace("\n", "\r")

    segments = [
        segment.strip("\x0b\x1c")
        for segment in raw_message.split("\r")
        if segment.strip("\x0b\x1c").strip()
    ]

    if not segments:
        return {}

    fields = segments[0].split("|")

    if fields[0] != "MSH":
        return {}

    return {
        "sending_application": fields[2] if len(fields) > 2 else "",
        "message_control_id": fields[9] if len(fields) > 9 else "",
        "message_type": fields[8] if len(fields) > 8 else ""
    }


def process_adt_message(raw_message):

    # Extract message header
    header = extract_message_header(raw_message)

    sending_app = header.get("sending_application") or None
    control_id = header.get("message_control_id") or None

    if not sending_app or not control_id:
        raise ValueError(
            "MSH-3 sending application and MSH-10 control ID are required"
        )

    # Check for duplicate message
    existing_message = HL7Message.query.filter_by(
        sending_app=sending_app,
        control_id=control_id
    ).first()

    if existing_message:
        raise DuplicateMessageError("HL7 message already received")

    # Save original message
    hl7_record = HL7Message(
        sending_app=sending_app,
        control_id=control_id,
        message_type=header.get("message_type") or None,
        raw=raw_message,
        status="RECEIVED"
    )

    db.session.add(hl7_record)
    db.session.commit()

    message_id = hl7_record.message_id

    try:

        # Parse HL7 message
        parsed_data = parser.parse_hl7(raw_message)
        patient_data = parsed_data["patient"]

        # Convert HL7 data into FHIR resources
        fhir_resources = transform.transform_to_fhir(parsed_data)

        patient = fhir_resources["Patient"]
        encounter = fhir_resources["Encounter"]

        # Save or update Patient
        patient_record = db.session.get(FHIRPatient, patient["id"])

        if patient_record is None:
            patient_record = FHIRPatient(id=patient["id"])
            db.session.add(patient_record)

        patient_record.identifier = patient_data["patient_id"]
        patient_record.family = patient_data["family_name"]
        patient_record.given = patient_data["given_name"]

        patient_record.birth_date = datetime.strptime(
            patient_data["birth_date"], "%Y-%m-%d"
        ).date()

        patient_record.resource = patient

        # Save or update Encounter
        encounter_record = db.session.get(
            FHIREncounter, encounter["id"]
        )

        if encounter_record is None:
            encounter_record = FHIREncounter(
                id=encounter["id"],
                patient_id=patient["id"]
            )
            db.session.add(encounter_record)

        encounter_record.status = encounter["status"]
        encounter_record.class_ = encounter["class"]["code"]
        encounter_record.patient_id = patient["id"]

        period = encounter.get("period", {})

        if period.get("start"):
            encounter_record.period_start = datetime.fromisoformat(
                period["start"]
            )

        if period.get("end"):
            encounter_record.period_end = datetime.fromisoformat(
                period["end"]
            )

        location_text = " ".join(
            item["location"]["display"]
            for item in encounter.get("location", [])
        )

        if location_text:
            encounter_record.location = location_text

        encounter_record.resource = encounter

        # Update message status
        hl7_record.status = "TRANSFORMED"
        hl7_record.error = None

        db.session.commit()

        return {
            "control_id": control_id,
            "fhir_resources": fhir_resources
        }

    except Exception as error:

        db.session.rollback()

        # Retrieve the saved HL7 message
        failed_record = db.session.get(HL7Message, message_id)

        if failed_record:
            failed_record.status = "FAILED"
            failed_record.error = str(error)
            db.session.commit()

        raise
