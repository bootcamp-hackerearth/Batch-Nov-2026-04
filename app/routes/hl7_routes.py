from app.extensions import db
from app.models import HL7Message, FHIRResource
from flask import Blueprint, request, jsonify
from pathlib import Path
import sys

# Locate the original CLI project
CLI_PATH = Path(__file__).resolve().parents[2] / "Batch-Nov-2026-04"
sys.path.insert(0, str(CLI_PATH))

# Reuse your existing duplicate-checking function
from messages.check_duplicates import check_duplicate

hl7_bp = Blueprint("hl7", __name__)


def parse_hl7(message):

    segments = message.strip().splitlines()

    msh = next((s.split("|") for s in segments if s.startswith("MSH|")), None)
    pid = next((s.split("|") for s in segments if s.startswith("PID|")), None)
    pv1 = next((s.split("|") for s in segments if s.startswith("PV1|")), None)

    if not msh or not pid:
        raise ValueError("Invalid HL7 message: MSH or PID segment missing")

    sending_app = msh[2] if len(msh) > 2 else ""
    message_type = msh[8].split("^") if len(msh) > 8 else []
    control_id = msh[9] if len(msh) > 9 else ""

    if not sending_app or not control_id:
        raise ValueError("Sending application and control ID are required")

    patient_id = pid[3] if len(pid) > 3 else ""
    patient_name = pid[5].split("^") if len(pid) > 5 else []

    birth_date = pid[7] if len(pid) > 7 else ""

    patient = {
        "resourceType": "Patient",
        "identifier": [{"value": patient_id}],
        "name": [{
            "family": patient_name[0] if patient_name else "",
            "given": patient_name[1:2] if len(patient_name) > 1 else []
        }],
        "birthDate": (
            f"{birth_date[:4]}-{birth_date[4:6]}-{birth_date[6:8]}"
            if len(birth_date) == 8 else None
        )
    }

    encounter = None

    if pv1:
        location = pv1[3].split("^") if len(pv1) > 3 else []

        encounter = {
            "resourceType": "Encounter",
            "status": "in-progress",
            "class": {
                "code": pv1[2] if len(pv1) > 2 else ""
            },
            "location": [{
                "location": {
                    "display": " ".join(location[:3])
                }
            }] if location else []
        }

    return {
        "message": {
            "sending_application": sending_app,
            "message_type": message_type[0] if message_type else "",
            "trigger_event": message_type[1] if len(message_type) > 1 else "",
            "control_id": control_id
        },
        "patient": patient,
        "encounter": encounter
    }


'''@hl7_bp.route("/process", methods=["POST"])

def process_hl7():

    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not message:
        return jsonify({"error": "HL7 message is required"}), 400

    try:
        result = parse_hl7(message)

        sending_app = result["message"]["sending_application"]
        control_id = result["message"]["control_id"]

        # Check duplicate
        duplicate = check_duplicate(sending_app, control_id)

        if duplicate:
            return jsonify({
                "error": "Duplicate HL7 message",
                "control_id": control_id
            }), 409

        # Save original HL7 message
        hl7_record = HL7Message(
            message_type=result["message"]["message_type"],
            message_control_id=control_id,
            raw_message=message,
            processing_status="processed"
        )

        db.session.add(hl7_record)
        db.session.flush()

        # Save Patient FHIR resource
        patient_resource = result["patient"]

        db.session.add(FHIRResource(
            resource_type="Patient",
            resource_id=patient_resource["identifier"][0]["value"],
            hl7_message_id=hl7_record.id,
            resource_data=patient_resource
        ))

        # Save Encounter FHIR resource if available
        encounter_resource = result["encounter"]

        if encounter_resource:
            db.session.add(FHIRResource(
                resource_type="Encounter",
                resource_id=control_id,
                hl7_message_id=hl7_record.id,
                resource_data=encounter_resource
            ))

        db.session.commit()

        return jsonify({
            "message": "HL7 processed and saved successfully",
            "hl7_message_id": hl7_record.id,
            "fhir_resources_saved": 1 + (1 if encounter_resource else 0),
            "result": result
        }), 201

    except ValueError as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500'''

@hl7_bp.route("/process", methods=["POST"])
def process_hl7():

    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not message:
        return jsonify({"error": "HL7 message is required"}), 400

    try:
        result = parse_hl7(message)

        sending_app = result["message"]["sending_application"]
        control_id = result["message"]["control_id"]

        # Check duplicate
        duplicate = check_duplicate(sending_app, control_id)

        if duplicate:
            return jsonify({
                "error": "Duplicate HL7 message",
                "control_id": control_id
            }), 409

        # Save original HL7 message
        hl7_record = HL7Message(
            message_type=result["message"]["message_type"],
            message_control_id=control_id,
            raw_message=message,
            processing_status="pending"
        )

        db.session.add(hl7_record)
        db.session.flush()

        # Save Patient resource
        patient_resource = result["patient"]

        db.session.add(FHIRResource(
            resource_type="Patient",
            resource_id=patient_resource["identifier"][0]["value"],
            hl7_message_id=hl7_record.id,
            resource_data=patient_resource
        ))

        # Save Encounter resource
        encounter_resource = result["encounter"]

        if encounter_resource:
            db.session.add(FHIRResource(
                resource_type="Encounter",
                resource_id=control_id,
                hl7_message_id=hl7_record.id,
                resource_data=encounter_resource
            ))

        hl7_record.processing_status = "processed"

        db.session.commit()

        return jsonify({
            "message": "HL7 processed successfully",
            "hl7_message_id": hl7_record.id,
            "status": "processed"
        }), 201

    except ValueError as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


