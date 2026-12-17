
from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models import Encounter, Patient
from datetime import datetime
from sqlalchemy.exc import IntegrityError

encounter_bp = Blueprint("encounters", __name__)


def encounter_to_dict(e):
    return {
        "id": e.id,
        "patient_id": e.patient_id,
        "practitioner_id": e.practitioner_id,
        "organization_id": e.organization_id,
        "location_id": e.location_id,
        "encounter_type": e.encounter_type,
        "status": e.status,
        "start_time": e.start_time.isoformat() if e.start_time else None,
        "end_time": e.end_time.isoformat() if e.end_time else None
    }


# 1. GET ALL ENCOUNTERS
@encounter_bp.route("/", methods=["GET"])
def get_encounters():

    encounters = Encounter.query.all()

    return jsonify([
        encounter_to_dict(e) for e in encounters
    ]), 200


# 2. GET ENCOUNTER BY ID
@encounter_bp.route("/<int:id>", methods=["GET"])
def get_encounter(id):

    encounter = db.session.get(Encounter, id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    return jsonify(encounter_to_dict(encounter)), 200


# 3. GET ENCOUNTERS BY PATIENT ID
@encounter_bp.route("/patient/<int:patient_id>", methods=["GET"])
def get_patient_encounters(patient_id):

    patient = db.session.get(Patient, patient_id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    encounters = Encounter.query.filter_by(
        patient_id=patient_id
    ).all()

    return jsonify([
        encounter_to_dict(e) for e in encounters
    ]), 200


# 4. CREATE ENCOUNTER
@encounter_bp.route("/", methods=["POST"])
def create_encounter():

    data = request.get_json(silent=True) or {}

    if not data.get("patient_id"):
        return jsonify({"error": "Patient ID is required"}), 400

    patient = db.session.get(Patient, data["patient_id"])

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    try:
        start_time = (
            datetime.fromisoformat(data["start_time"])
            if data.get("start_time") else None
        )

        end_time = (
            datetime.fromisoformat(data["end_time"])
            if data.get("end_time") else None
        )

    except ValueError:
        return jsonify({
            "error": "Invalid datetime format. Use YYYY-MM-DDTHH:MM:SS"
        }), 400

    encounter = Encounter(
        patient_id=data["patient_id"],
        practitioner_id=data.get("practitioner_id"),
        organization_id=data.get("organization_id"),
        location_id=data.get("location_id"),
        encounter_type=data.get("encounter_type"),
        status=data.get("status", "planned"),
        start_time=start_time,
        end_time=end_time
    )

    try:
        db.session.add(encounter)
        db.session.commit()

        return jsonify({
            "message": "Encounter created successfully",
            "encounter": encounter_to_dict(encounter)
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Invalid related record or database constraint"
        }), 409


# 5. UPDATE ENCOUNTER
@encounter_bp.route("/<int:id>", methods=["PUT"])
def update_encounter(id):

    encounter = db.session.get(Encounter, id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    data = request.get_json(silent=True) or {}

    if "patient_id" in data:
        patient = db.session.get(Patient, data["patient_id"])

        if not patient:
            return jsonify({"error": "Patient not found"}), 404

        encounter.patient_id = data["patient_id"]

    for field in [
        "practitioner_id",
        "organization_id",
        "location_id",
        "encounter_type",
        "status"
    ]:
        if field in data:
            setattr(encounter, field, data[field])

    try:
        if "start_time" in data:
            encounter.start_time = (
                datetime.fromisoformat(data["start_time"])
                if data["start_time"] else None
            )

        if "end_time" in data:
            encounter.end_time = (
                datetime.fromisoformat(data["end_time"])
                if data["end_time"] else None
            )

    except ValueError:
        return jsonify({
            "error": "Invalid datetime format"
        }), 400

    try:
        db.session.commit()

        return jsonify({
            "message": "Encounter updated successfully",
            "encounter": encounter_to_dict(encounter)
        }), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Invalid related record or database constraint"
        }), 409


# 6. DELETE ENCOUNTER
@encounter_bp.route("/<int:id>", methods=["DELETE"])
def delete_encounter(id):

    encounter = db.session.get(Encounter, id)

    if not encounter:
        return jsonify({"error": "Encounter not found"}), 404

    try:
        db.session.delete(encounter)
        db.session.commit()

        return jsonify({
            "message": "Encounter deleted successfully"
        }), 200

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "error": "Encounter cannot be deleted because related records exist"
        }), 409
