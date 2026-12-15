
from flask import Blueprint, request, jsonify
from extensions import db
from models import HL7Message, FHIRPatient, FHIREncounter
from hl7_to_fhir.parser import parse_hl7
from hl7_to_fhir.transform import transform_to_fhir
from datetime import datetime, date
from uuid import uuid4
from sqlalchemy.exc import IntegrityError

message_bp = Blueprint("message", __name__)


@message_bp.route("/messages", methods=["GET"])
def get_messages():
    return {
        "message": "HL7 Message API is working!"
    }, 200


@message_bp.route("/hl7-message", methods=["POST"])
def create_hl7_message():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    sending_app = data.get("sending_app")
    control_id = data.get("control_id")
    raw = data.get("raw")

    if not sending_app or not control_id or not raw:
        return jsonify({"error": "Required fields are missing"}), 400

    if not isinstance(raw, str):
        return jsonify({"error": "Raw HL7 message must be a string"}), 400

    # Validate MSH segment
    msh = raw.replace("\r\n", "\r").replace("\n", "\r").split("\r")[0]
    segments = msh.split("|")

    if len(segments) <= 9 or segments[0] != "MSH":
        return jsonify({"error": "Invalid HL7 message"}), 400

    if segments[2] != sending_app or segments[9] != control_id:
        return jsonify({
            "error": "JSON data does not match HL7 message"
        }), 400

    # Check duplicate in MySQL
    existing_message = HL7Message.query.filter_by(
        sending_app=sending_app,
        control_id=control_id
    ).first()

    if existing_message:
        return jsonify({
            "error": "Duplicate HL7 message detected"
        }), 409

    try:
        # Parse HL7 message
        parsed = parse_hl7(raw)

        patient_data = parsed["patient"]
        encounter_data = parsed["encounter"]

        # Find existing Patient using MRN
        patient = FHIRPatient.query.filter_by(
            mrn=patient_data["patient_id"]
        ).first()

        # Create Patient if not already available
        if not patient:
            patient = FHIRPatient(
                patient_id=str(uuid4()),
                mrn=patient_data["patient_id"],
                given_name=patient_data["given_name"],
                family_name=patient_data["family_name"],
                gender=patient_data.get("gender", "unknown"),
                birth_date=date.fromisoformat(
                    patient_data["birth_date"]
                ),
                created_at=datetime.utcnow()
            )
            db.session.add(patient)
            db.session.flush()

        # Create Encounter
        encounter_id = str(uuid4())

        start_date = (
            datetime.fromisoformat(encounter_data["start"])
            if encounter_data.get("start") else None
        )

        end_date = (
            datetime.fromisoformat(encounter_data["end"])
            if encounter_data.get("end") else None
        )

        encounter = FHIREncounter(
            encounter_id=encounter_id,
            patient_id=patient.patient_id,
            status=encounter_data["status"],
            encounter_class=encounter_data["patient_class"],
            start_date=start_date,
            end_date=end_date,
            created_at=datetime.utcnow()
        )

        db.session.add(encounter)

        # Prepare FHIR resources using the existing transformer
        patient_data["resource_id"] = patient.patient_id
        encounter_data["resource_id"] = encounter_id

        fhir_resources = transform_to_fhir(parsed)

        # Save HL7 message
        message = HL7Message(
            message_id=str(uuid4()),
            sending_app=sending_app,
            control_id=control_id,
            message_type=segments[8],
            raw=raw,
            status="processed",
            received_at=datetime.utcnow(),
            processed_at=datetime.utcnow()
        )

        db.session.add(message)

        # Save everything together
        db.session.commit()

        return jsonify({
            "message": "HL7 message processed successfully",
            "message_id": message.message_id,
            "patient": fhir_resources["Patient"],
            "encounter": fhir_resources["Encounter"]
        }), 201

    except ValueError as e:
        db.session.rollback()
        return jsonify({
            "error": str(e)
        }), 400

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Duplicate or database constraint violation"
        }), 409

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "HL7 processing failed"
        }), 500
