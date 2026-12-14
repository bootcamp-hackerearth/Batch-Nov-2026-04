import json
from pathlib import Path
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


# Search Observations
@fhir_bp.route("/fhir/R4/Observation", methods=["GET"])
def search_observations():

    patient_id = request.args.get("patient")
    category = request.args.get("category")

    if not patient_id or not category:
        return {
            "error": "Patient and category parameters are required"
        }, 400

    file_path = (
        Path(__file__).resolve().parent.parent
        / "samples"
        / "observations.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        observations = json.load(file)

    matching_observations = []

    for observation in observations:

        patient_reference = observation.get(
            "subject", {}
        ).get("reference")

        categories = observation.get("category", [])

        category_matches = any(
            coding.get("code") == category
            for item in categories
            for coding in item.get("coding", [])
        )

        if (
            patient_reference == f"Patient/{patient_id}"
            and category_matches
        ):
            matching_observations.append(observation)

    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(matching_observations),
        "entry": [
            {"resource": observation}
            for observation in matching_observations
        ]
    }, 200


# Search MedicationRequests
@fhir_bp.route("/fhir/R4/MedicationRequest", methods=["GET"])
def search_medication_requests():

    patient_id = request.args.get("patient")
    status = request.args.get("status")

    if not patient_id or not status:
        return {
            "error": "Patient and status parameters are required"
        }, 400

    file_path = (
        Path(__file__).resolve().parent.parent
        / "samples"
        / "medication_requests.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        medications = json.load(file)

    matching_medications = []

    for medication in medications:

        patient_reference = medication.get(
            "subject", {}
        ).get("reference")

        medication_status = medication.get("status")

        if (
            patient_reference == f"Patient/{patient_id}"
            and medication_status == status
        ):
            matching_medications.append(medication)

    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(matching_medications),
        "entry": [
            {"resource": medication}
            for medication in matching_medications
        ]
    }, 200
