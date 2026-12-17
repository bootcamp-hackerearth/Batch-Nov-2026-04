
from flask import Blueprint, jsonify, request

from database.models import Patient
from database.orm import SessionLocal
from services.auth_service import require_scope


patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/<patient_id>", methods=["GET"])
@require_scope("patient/Patient.read")
def get_patient(patient_id):
    session = SessionLocal()
    try:
        patient = session.query(Patient).filter_by(id=patient_id).first()

        if patient is None:
            return {"error": "Patient not found"}, 404

        return jsonify(patient.resource), 200
    finally:
        session.close()


@patient_bp.route("", methods=["GET"])
@require_scope("patient/Patient.read")
def search_patient():
    identifier = request.args.get("identifier")

    if not identifier:
        return {"error": "Identifier parameter is required"}, 400

    session = SessionLocal()
    try:
        patients = session.query(Patient).filter_by(
            identifier=identifier
        ).all()

        return jsonify({
            "resourceType": "Bundle",
            "type": "searchset",
            "total": len(patients),
            "entry": [
                {"resource": patient.resource}
                for patient in patients
            ]
        }), 200
    finally:
        session.close()
