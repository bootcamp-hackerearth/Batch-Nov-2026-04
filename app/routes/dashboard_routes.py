
from flask import Blueprint, jsonify
from app.models import Patient, Encounter, HL7Message, FHIRResource

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/summary", methods=["GET"])
def dashboard_summary():

    total_patients = Patient.query.count()
    total_encounters = Encounter.query.count()
    total_hl7_messages = HL7Message.query.count()
    total_fhir_resources = FHIRResource.query.count()

    return jsonify({
        "message": "Dashboard summary retrieved successfully",
        "summary": {
            "total_patients": total_patients,
            "total_encounters": total_encounters,
            "total_hl7_messages": total_hl7_messages,
            "total_fhir_resources": total_fhir_resources
        }
    }), 200
