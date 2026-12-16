from flask import Blueprint, jsonify, request

from database.orm import SessionLocal
from database.models import Patient


patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/<patient_id>", methods=["GET"])
def read_patient(patient_id):
    session = SessionLocal()

    try:
        patient = (
            session.query(Patient)
            .filter_by(id=patient_id)
            .first()
        )

        if patient is None:
            return jsonify({
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": "error",
                    "code": "not-found",
                    "diagnostics": "Patient not found"
                }]
            }), 404

        return jsonify(patient.resource), 200

    finally:
        session.close()


@patient_bp.route("", methods=["GET"])
def search_patient():
    identifier = request.args.get("identifier")

    if not identifier:
        return jsonify({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": "error",
                "code": "required",
                "diagnostics": "Identifier parameter is required"
            }]
        }), 400

    session = SessionLocal()

    try:
        patients = (
            session.query(Patient)
            .filter_by(identifier=identifier)
            .all()
        )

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
