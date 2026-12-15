
from flask import Blueprint, request, jsonify
from extensions import db
from models import FHIRPatient, FHIRObservation, FHIRMedicationRequest
from datetime import datetime
from uuid import uuid4

clinical_bp = Blueprint("clinical", __name__)


@clinical_bp.route("/fhir/R4/Observation", methods=["POST"])
def create_observation():
    data = request.get_json() or {}

    if not data.get("patient_id") or not data.get("code") or data.get("value") is None:
        return jsonify({"error": "patient_id, code and value are required"}), 400

    if not db.session.get(FHIRPatient, data["patient_id"]):
        return jsonify({"error": "Patient not found"}), 404

    observation = FHIRObservation(
        observation_id=str(uuid4()),
        patient_id=data["patient_id"],
        code=data["code"],
        display=data.get("display"),
        value=data["value"],
        unit=data.get("unit"),
        status=data.get("status", "final"),
        effective_date=datetime.fromisoformat(data["effective_date"]) if data.get("effective_date") else None,
        created_at=datetime.now()
    )

    db.session.add(observation)
    db.session.commit()

    return jsonify({
        "resourceType": "Observation",
        "id": observation.observation_id,
        "status": observation.status,
        "subject": {"reference": f"Patient/{observation.patient_id}"},
        "code": {"text": observation.display or observation.code},
        "valueQuantity": {
            "value": observation.value,
            "unit": observation.unit
        }
    }), 201


@clinical_bp.route("/fhir/R4/Observation", methods=["GET"])
def get_observations():
    patient_id = request.args.get("patient")

    if not patient_id:
        return jsonify({"error": "patient parameter is required"}), 400

    observations = FHIRObservation.query.filter_by(patient_id=patient_id).all()

    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(observations),
        "entry": [
            {
                "resource": {
                    "resourceType": "Observation",
                    "id": item.observation_id,
                    "status": item.status,
                    "subject": {"reference": f"Patient/{item.patient_id}"},
                    "code": {"text": item.display or item.code},
                    "valueQuantity": {
                        "value": item.value,
                        "unit": item.unit
                    }
                }
            }
            for item in observations
        ]
    }), 200


@clinical_bp.route("/fhir/R4/MedicationRequest", methods=["POST"])
def create_medication_request():
    data = request.get_json() or {}

    if not data.get("patient_id") or not data.get("medication_name"):
        return jsonify({"error": "patient_id and medication_name are required"}), 400

    if not db.session.get(FHIRPatient, data["patient_id"]):
        return jsonify({"error": "Patient not found"}), 404

    medication = FHIRMedicationRequest(
        medication_request_id=str(uuid4()),
        patient_id=data["patient_id"],
        medication_name=data["medication_name"],
        dosage=data.get("dosage"),
        frequency=data.get("frequency"),
        status=data.get("status", "active"),
        authored_on=datetime.now(),
        created_at=datetime.now()
    )

    db.session.add(medication)
    db.session.commit()

    return jsonify({
        "resourceType": "MedicationRequest",
        "id": medication.medication_request_id,
        "status": medication.status,
        "subject": {"reference": f"Patient/{medication.patient_id}"},
        "medicationCodeableConcept": {"text": medication.medication_name},
        "dosageInstruction": [{
            "text": f"{medication.dosage or ''} {medication.frequency or ''}".strip()
        }]
    }), 201


@clinical_bp.route("/fhir/R4/MedicationRequest", methods=["GET"])
def get_medication_requests():
    patient_id = request.args.get("patient")

    if not patient_id:
        return jsonify({"error": "patient parameter is required"}), 400

    medications = FHIRMedicationRequest.query.filter_by(patient_id=patient_id).all()

    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(medications),
        "entry": [
            {
                "resource": {
                    "resourceType": "MedicationRequest",
                    "id": item.medication_request_id,
                    "status": item.status,
                    "subject": {"reference": f"Patient/{item.patient_id}"},
                    "medicationCodeableConcept": {"text": item.medication_name}
                }
            }
            for item in medications
        ]
    }), 200
