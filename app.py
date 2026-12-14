
import os
import json
from pathlib import Path
from flask import Flask, jsonify,request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from urllib.parse import quote_plus
from sqlalchemy import func
from datetime import datetime

load_dotenv()

app = Flask(__name__)

password = quote_plus(os.getenv("DB_PASSWORD", ""))

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
    f"{password}@{os.getenv('DB_HOST', 'localhost')}:"
    f"{os.getenv('DB_PORT', '3306')}/"
    f"{os.getenv('DB_NAME', 'healthcare_interop')}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class HL7Message(db.Model):
    __tablename__ = "hl7_message"

    id = db.Column(db.Integer, primary_key=True)
    sending_application = db.Column(db.String(100), nullable=False)
    message_control_id = db.Column(db.String(100), nullable=False)
    message_type = db.Column(db.String(50), nullable=False)
    raw_message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="RECEIVED")
    received_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class FHIRPatient(db.Model):
    __tablename__ = "fhir_patient"

    id = db.Column(db.String(100), primary_key=True)
    identifier = db.Column(db.String(100))
    family = db.Column(db.String(100))
    given = db.Column(db.String(100))
    birth_date = db.Column(db.Date)
    resource = db.Column(db.JSON)


class FHIREncounter(db.Model):
    __tablename__ = "fhir_encounter"

    id = db.Column(db.String(100), primary_key=True)
    patient_id = db.Column(
        db.String(100),
        db.ForeignKey("fhir_patient.id")
    )
    status = db.Column(db.String(30))
    class_ = db.Column("class", db.String(10))
    period_start = db.Column(db.DateTime)
    period_end = db.Column(db.DateTime)
    location = db.Column(db.String(255))
    resource = db.Column(db.JSON)

class OAuthClient(db.Model):
    __tablename__ = "oauth_client"

    client_id = db.Column(db.String(100), primary_key=True)
    secret_hash = db.Column(db.String(255), nullable=False)
    scopes = db.Column(db.Text)
    active = db.Column(db.Boolean, default=True)


class AccessLog(db.Model):
    __tablename__ = "access_log"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    client_id = db.Column(db.String(100))
    method = db.Column(db.String(10))
    path = db.Column(db.String(255))
    scope_checked = db.Column(db.String(100))
    status_code = db.Column(db.Integer)


@app.route("/db-check")
def db_check():
    try:
        count = db.session.query(HL7Message).count()

        return jsonify({
            "status": "success",
            "message": "MySQL connected successfully!",
            "table": "hl7_message",
            "record_count": count
        })

    except Exception as error:
        db.session.rollback()
        app.logger.exception("Database connection failed")

        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500


@app.route("/")
def home():
    return "Welcome to HC-CP-04 Healthcare Interoperability Project!"


@app.route("/health")
def health_check():
    return jsonify({
        "status": "success",
        "message": "Application is running",
        "project": "HC-CP-04"
    })

#patient route
@app.route("/fhir/R4/Patient/<patient_id>", methods=["GET"])
def get_patient(patient_id):
    patient = FHIRPatient.query.get(patient_id)

    if patient is None:
        return {
            "error": "Patient not found"
        }, 404

    return patient.resource, 200

@app.route("/fhir/R4/Patient", methods=["GET"])
def search_patient():
    mrn = request.args.get("identifier")

    if not mrn:
        return {
            "error": "Identifier parameter is required"
        }, 400

    patient = FHIRPatient.query.filter_by(
        identifier=mrn
    ).first()

    if patient is None:
        return {
            "error": "Patient not found"
        }, 404

    return patient.resource, 200

#Encounter route
@app.route("/fhir/R4/Encounter", methods=["GET"])
def search_encounters():

    patient_id = request.args.get("patient")
    date_filter = request.args.get("date")

    if not patient_id:
        return {"error": "Patient parameter is required"}, 400

    query = FHIREncounter.query.filter_by(
        patient_id=patient_id
    )

    if date_filter and date_filter.startswith("ge"):
        date_value = date_filter[2:]

        try:
            start_date = datetime.strptime(
                date_value, "%Y-%m-%d"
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

@app.route("/fhir/R4/Observation", methods=["GET"])
def search_observations():

    patient_id = request.args.get("patient")
    category = request.args.get("category")

    if not patient_id or not category:
        return {
            "error": "Patient and category parameters are required"
        }, 400

    file_path = (
        Path(__file__).resolve().parent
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

@app.route("/fhir/R4/MedicationRequest", methods=["GET"])
def search_medication_requests():

    patient_id = request.args.get("patient")
    status = request.args.get("status")

    if not patient_id or not status:
        return {
            "error": "Patient and status parameters are required"
        }, 400

    file_path = (
        Path(__file__).resolve().parent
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


if __name__ == "__main__":
    app.run(debug=True)
