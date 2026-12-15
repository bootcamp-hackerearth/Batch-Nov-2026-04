
from flask import Blueprint, request, jsonify
from extensions import db
from models import FHIRPatient
from datetime import datetime, date
from uuid import uuid4

patient_bp = Blueprint("patient", __name__)


def patient_to_json(patient):
    return {
        "resourceType": "Patient",
        "id": patient.patient_id,
        "identifier": [{"value": patient.mrn}],
        "name": [{
            "given": [patient.given_name],
            "family": patient.family_name
        }],
        "gender": patient.gender,
        "birthDate": patient.birth_date.isoformat() if patient.birth_date else None
    }


@patient_bp.route("/fhir/R4/Patient", methods=["POST"])
def create_patient():
    data = request.get_json()

    if not data or not data.get("mrn") or not data.get("given_name") or not data.get("family_name"):
        return jsonify({"error": "Required fields are missing"}), 400

    if FHIRPatient.query.filter_by(mrn=data["mrn"]).first():
        return jsonify({"error": "Patient MRN already exists"}), 409

    birth_date = None

    if data.get("birth_date"):
        try:
            birth_date = date.fromisoformat(data["birth_date"])
        except ValueError:
            return jsonify({"error": "Invalid birth_date. Use YYYY-MM-DD"}), 400

    patient = FHIRPatient(
        patient_id=str(uuid4()),
        mrn=data["mrn"],
        given_name=data["given_name"],
        family_name=data["family_name"],
        gender=data.get("gender"),
        birth_date=birth_date,
        created_at=datetime.now()
    )

    db.session.add(patient)
    db.session.commit()

    return jsonify(patient_to_json(patient)), 201


@patient_bp.route("/fhir/R4/Patient/<patient_id>", methods=["GET"])
def get_patient(patient_id):
    patient = db.session.get(FHIRPatient, patient_id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(patient_to_json(patient)), 200


@patient_bp.route("/fhir/R4/Patient", methods=["GET"])
def search_patient():
    mrn = request.args.get("identifier")

    if not mrn:
        return jsonify({"error": "identifier (MRN) is required"}), 400

    patient = FHIRPatient.query.filter_by(mrn=mrn).first()

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(patient_to_json(patient)), 200


@patient_bp.route("/fhir/R4/Patient/<patient_id>", methods=["PUT"])
def update_patient(patient_id):
    patient = db.session.get(FHIRPatient, patient_id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json() or {}

    patient.given_name = data.get("given_name", patient.given_name)
    patient.family_name = data.get("family_name", patient.family_name)
    patient.gender = data.get("gender", patient.gender)

    if "birth_date" in data:
        try:
            patient.birth_date = date.fromisoformat(data["birth_date"]) if data["birth_date"] else None
        except ValueError:
            return jsonify({"error": "Invalid birth_date"}), 400

    db.session.commit()

    return jsonify(patient_to_json(patient)), 200


@patient_bp.route("/fhir/R4/Patient/<patient_id>", methods=["DELETE"])
def delete_patient(patient_id):
    patient = db.session.get(FHIRPatient, patient_id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    db.session.delete(patient)
    db.session.commit()

    return jsonify({"message": "Patient deleted successfully"}), 200

