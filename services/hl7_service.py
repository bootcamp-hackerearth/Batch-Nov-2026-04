from datetime import datetime
from extensions import db
from models import HL7Message, FHIRPatient, FHIREncounter
from hl7_to_fhir import parser, transform


class DuplicateMessageError(Exception):
    pass


def process_adt_message(raw_message):

    #Parse the incoming HL7 message
    parsed_data = parser.parse_hl7(raw_message)

    message_data = parsed_data["message"]
    patient_data = parsed_data["patient"]

    sending_app = message_data["sending_application"]
    control_id = message_data["control_id"]

    #Check for duplicate messages
    existing_message = HL7Message.query.filter_by(
        sending_application=sending_app,
        message_control_id=control_id
    ).first()

    if existing_message:
        raise DuplicateMessageError("HL7 message already received")

    #Transform HL7 data into FHIR resources
    fhir_resources = transform.transform_to_fhir(parsed_data)

    patient = fhir_resources["Patient"]
    encounter = fhir_resources["Encounter"]

    #Create HL7 message record
    hl7_record = HL7Message(
        sending_application=sending_app,
        message_control_id=control_id,
        message_type=(
            message_data["message_type"]
            + "^"
            + message_data["trigger_event"]
        ),
        raw_message=raw_message,
        status="RECEIVED"
    )

    db.session.add(hl7_record)
    db.session.flush()

    #Save or update Patient
    patient_record = db.session.get(FHIRPatient, patient["id"])

    birth_date = datetime.strptime(
        patient_data["birth_date"], "%Y-%m-%d"
    ).date()

    if patient_record is None:
        patient_record = FHIRPatient(
            id=patient["id"],
            identifier=patient_data["patient_id"],
            family=patient_data["family_name"],
            given=patient_data["given_name"],
            birth_date=birth_date,
            resource=patient
        )

        db.session.add(patient_record)

    else:
        patient_record.identifier = patient_data["patient_id"]
        patient_record.family = patient_data["family_name"]
        patient_record.given = patient_data["given_name"]
        patient_record.birth_date = birth_date
        patient_record.resource = patient

    #Save or update Encounter
    encounter_record = db.session.get(
        FHIREncounter, encounter["id"]
    )

    period = encounter.get("period", {})
    start = period.get("start")
    end = period.get("end")

    location_text = " ".join(
        item["location"]["display"]
        for item in encounter.get("location", [])
    )

    if encounter_record is None:

        encounter_record = FHIREncounter(
            id=encounter["id"],
            patient_id=patient["id"],
            status=encounter["status"],
            class_=encounter["class"]["code"],
            period_start=datetime.fromisoformat(start) if start else None,
            period_end=datetime.fromisoformat(end) if end else None,
            location=location_text,
            resource=encounter
        )

        db.session.add(encounter_record)

    else:
        encounter_record.status = encounter["status"]
        encounter_record.class_ = encounter["class"]["code"]

        if start:
            encounter_record.period_start = datetime.fromisoformat(start)

        if end:
            encounter_record.period_end = datetime.fromisoformat(end)

        if location_text:
            encounter_record.location = location_text

        encounter_record.resource = encounter

    #Mark message as transformed
    hl7_record.status = "TRANSFORMED"

    #Save all changes
    db.session.commit()

    return {
        "control_id": control_id,
        "fhir_resources": fhir_resources
    }
