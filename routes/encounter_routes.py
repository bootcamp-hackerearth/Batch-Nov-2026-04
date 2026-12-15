
from flask import Blueprint, request, jsonify
from extensions import db
from models import FHIREncounter, FHIRPatient
from datetime import datetime
from uuid import uuid4

encounter_bp = Blueprint("encounter", __name__)


def encounter_to_json(encounter):
    return {
        "resourceType": "Encounter",
        "id": encounter.encounter_id,
        "status": encounter.status,
        "class": encounter.encounter_class,
        "subject": {
            "reference": f"Patient/{encounter.patient_id}"
        },
        "period": {
            "start": encounter.start_date.isoformat() if encounter.start_date else None,
            "end": encounter.end_date.isoformat() if encounter.end_date else None
        }
    }


@encounter_bp.route("/fhir/R4/Encounter", methods=["POST"])
def create_encounter():
    data = request.get_json()

    if not data or not data.get("patient_id") or not data.get("status"):
        return jsonify({"error": "patient_id and status are required"}), 400

    patient = db.session.get(FHIRPatient, data["patient_id"])

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    encounter = FHIREncounter(
        encounter_id=str(uuid4()),
        patient_id=data["patient_id"],
        status=data["status"],
        encounter_class=data.get("encounter_class"),
        start_date=datetime.fromisoformat(data["start_date"]) if data.get("start_date") else None,
        end_date=datetime.fromisoformat(data["end_date"]) if data.get("end_date") else None,
        created_at=datetime.now()
    )

    db.session.add(encounter)
    db.session.commit()

    return jsonify(encounter_to_json(encounter)), 201


@encounter_bp.route("/fhir/R4/Encounter/<encounter_id>", methods=["GET"])
def get_encounter(encounter_id):
    encounter = db.session.get(FHIREncounter, encounter_id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    return jsonify(encounter_to_json(encounter)), 200


@encounter_bp.route("/fhir/R4/Encounter/<encounter_id>", methods=["PUT"])
def update_encounter(encounter_id):
    encounter = db.session.get(FHIREncounter, encounter_id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    data = request.get_json() or {}

    encounter.status = data.get("status", encounter.status)
    encounter.encounter_class = data.get("encounter_class", encounter.encounter_class)

    db.session.commit()

    return jsonify(encounter_to_json(encounter)), 200


@encounter_bp.route("/fhir/R4/Encounter/<encounter_id>", methods=["DELETE"])
def delete_encounter(encounter_id):
    encounter = db.session.get(FHIREncounter, encounter_id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    db.session.delete(encounter)
    db.session.commit()

    return jsonify({"message": "Encounter deleted successfully"}), 200

