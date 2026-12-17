
from datetime import datetime

from flask import Blueprint, jsonify, request

from database.orm import SessionLocal
from database.models import Encounter
from services.auth_service import require_scope


encounter_bp = Blueprint("encounter", __name__)


@encounter_bp.route("/<encounter_id>", methods=["GET"])
@require_scope("patient/Encounter.read")
def get_encounter(encounter_id):
    session = SessionLocal()
    try:
        encounter = session.query(Encounter).filter_by(id=encounter_id).first()

        if encounter is None:
            return {"error": "Encounter not found"}, 404

        return jsonify(encounter.resource), 200
    finally:
        session.close()


@encounter_bp.route("", methods=["GET"])
@require_scope("patient/Encounter.read")
def search_encounters():
    patient_id = request.args.get("patient")
    date_filter = request.args.get("date")

    if not patient_id:
        return {"error": "Patient parameter is required"}, 400

    session = SessionLocal()
    try:
        query = session.query(Encounter).filter_by(patient_id=patient_id)

        if date_filter and date_filter.startswith("ge"):
            try:
                start_date = datetime.strptime(date_filter[2:], "%Y-%m-%d")
            except ValueError:
                return {"error": "Invalid date format. Use date=geYYYY-MM-DD"}, 400

            query = query.filter(Encounter.period_start >= start_date)

        encounters = query.all()

        return jsonify({
            "resourceType": "Bundle",
            "type": "searchset",
            "total": len(encounters),
            "entry": [{"resource": e.resource} for e in encounters]
        }), 200
    finally:
        session.close()
