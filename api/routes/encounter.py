from datetime import datetime

from flask import Blueprint, jsonify, request

from database.orm import SessionLocal
from database.models import Encounter


encounter_bp = Blueprint("encounter", __name__)


@encounter_bp.route("/<encounter_id>", methods=["GET"])
def read_encounter(encounter_id):
    session = SessionLocal()

    try:
        encounter = (
            session.query(Encounter)
            .filter_by(id=encounter_id)
            .first()
        )

        if encounter is None:
            return jsonify({
                "resourceType": "OperationOutcome",
                "issue": [{
                    "severity": "error",
                    "code": "not-found",
                    "diagnostics": "Encounter not found"
                }]
            }), 404

        return jsonify(encounter.resource), 200

    finally:
        session.close()


@encounter_bp.route("", methods=["GET"])
def search_encounters():
    patient_id = request.args.get("patient")
    date_filter = request.args.get("date")

    if not patient_id:
        return jsonify({
            "resourceType": "OperationOutcome",
            "issue": [{
                "severity": "error",
                "code": "required",
                "diagnostics": "Patient parameter is required"
            }]
        }), 400

    session = SessionLocal()

    try:
        query = session.query(Encounter).filter_by(
            patient_id=patient_id
        )

        if date_filter:
            if not date_filter.startswith("ge"):
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{
                        "severity": "error",
                        "code": "not-supported",
                        "diagnostics": "Only ge date filtering is supported"
                    }]
                }), 400

            try:
                start_date = datetime.strptime(
                    date_filter[2:], "%Y-%m-%d"
                )
            except ValueError:
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{
                        "severity": "error",
                        "code": "value",
                        "diagnostics": "Invalid date format; expected geYYYY-MM-DD"
                    }]
                }), 400

            query = query.filter(
                Encounter.period_start >= start_date
            )

        encounters = query.all()

        return jsonify({
            "resourceType": "Bundle",
            "type": "searchset",
            "total": len(encounters),
            "entry": [
                {"resource": encounter.resource}
                for encounter in encounters
            ]
        }), 200

    finally:
        session.close()
