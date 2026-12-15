
from datetime import datetime

from flask import Blueprint, request

from models import FHIRPatient, FHIREncounter


fhir_bp = Blueprint("fhir", __name__)


# GET Patient by ID
@fhir_bp.route("/fhir/R4/Patient/<patient_id>", methods=["GET"])
def get_patient(patient_id):

    patient = FHIRPatient.query.get(patient_id)

    if patient is None:
        return {"error": "Patient not found"}, 404

    return patient.resource, 200


# Search Patient by identifier
@fhir_bp.route("/fhir/R4/Patient", methods=["GET"])
def search_patient():

    mrn = request.args.get("identifier")

    if not mrn:
        return {"error": "Identifier parameter is required"}, 400

    patient = FHIRPatient.query.filter_by(identifier=mrn).first()

    if patient is None:
        return {"error": "Patient not found"}, 404

    return patient.resource, 200


# Search Encounters
@fhir_bp.route("/fhir/R4/Encounter", methods=["GET"])
def search_encounters():

    patient_id = request.args.get("patient")
    date_filter = request.args.get("date")

    if not patient_id:
        return {"error": "Patient parameter is required"}, 400

    query = FHIREncounter.query.filter_by(patient_id=patient_id)

    if date_filter and date_filter.startswith("ge"):
        try:
            start_date = datetime.strptime(
                date_filter[2:], "%Y-%m-%d"
            )
        except ValueError:
            return {"error": "Invalid date format"}, 400

        query = query.filter(
            FHIREncounter.period_start >= start_date
        )

    encounters = query.all()

    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(encounters),
        "entry": [
            {"resource": encounter.resource}
            for encounter in encounters
        ]
    }, 200
