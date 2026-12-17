
from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models import Patient
from datetime import date
from sqlalchemy.exc import IntegrityError

patient_bp = Blueprint("patients", __name__)


# 1. GET ALL PATIENTS
@patient_bp.route("/", methods=["GET"])
def get_patients():

    patients = Patient.query.all()

    result = []

    for p in patients:
        result.append({
            "id": p.id,
            "name": p.name,
            "mrn": p.mrn,
            "gender": p.gender,
            "date_of_birth": p.date_of_birth.isoformat() if p.date_of_birth else None,
            "phone": p.phone,
            "email": p.email,
            "address": p.address
        })

    return jsonify(result), 200


# 2. GET PATIENT BY ID
@patient_bp.route("/<int:id>", methods=["GET"])
def get_patient(id):

    patient = db.session.get(Patient, id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify({
        "id": patient.id,
        "name": patient.name,
        "mrn": patient.mrn,
        "gender": patient.gender,
        "date_of_birth": patient.date_of_birth.isoformat() if patient.date_of_birth else None,
        "phone": patient.phone,
        "email": patient.email,
        "address": patient.address
    }), 200


# 3. SEARCH PATIENT BY NAME
@patient_bp.route("/search", methods=["GET"])
def search_patient():

    name = request.args.get("name", "").strip()

    if not name:
        return jsonify({"error": "Name is required"}), 400

    patients = Patient.query.filter(
        Patient.name.ilike(f"%{name}%")
    ).all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "mrn": p.mrn
        }
        for p in patients
    ]), 200


# 4. CREATE PATIENT
@patient_bp.route("/", methods=["POST"])
def create_patient():

    data = request.get_json(silent=True) or {}

    if not data.get("name") or not data.get("mrn"):
        return jsonify({
            "error": "Name and MRN are required"
        }), 400

    try:
        dob = date.fromisoformat(data["date_of_birth"]) if data.get("date_of_birth") else None
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    patient = Patient(
        name=data["name"],
        mrn=data["mrn"],
        gender=data.get("gender"),
        date_of_birth=dob,
        phone=data.get("phone"),
        email=data.get("email"),
        address=data.get("address")
    )

    try:
        db.session.add(patient)
        db.session.commit()

        return jsonify({
            "message": "Patient created successfully",
            "id": patient.id,
            "name": patient.name,
            "mrn": patient.mrn
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "MRN already exists"}), 409


# 5. UPDATE PATIENT
@patient_bp.route("/<int:id>", methods=["PUT"])
def update_patient(id):

    patient = db.session.get(Patient, id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    data = request.get_json(silent=True) or {}

    if "name" in data:
        if not data["name"]:
            return jsonify({"error": "Name cannot be empty"}), 400
        patient.name = data["name"]

    if "mrn" in data:
        if not data["mrn"]:
            return jsonify({"error": "MRN cannot be empty"}), 400
        patient.mrn = data["mrn"]

    for field in ["gender", "phone", "email", "address"]:
        if field in data:
            setattr(patient, field, data[field])

    if "date_of_birth" in data:
        try:
            patient.date_of_birth = (
                date.fromisoformat(data["date_of_birth"])
                if data["date_of_birth"] else None
            )
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    try:
        db.session.commit()
        return jsonify({"message": "Patient updated successfully"}), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "MRN already exists"}), 409


# 6. DELETE PATIENT
@patient_bp.route("/<int:id>", methods=["DELETE"])
def delete_patient(id):

    patient = db.session.get(Patient, id)

    if not patient:
        return jsonify({"error": "Patient not found"}), 404

    try:
        db.session.delete(patient)
        db.session.commit()

        return jsonify({
            "message": "Patient deleted successfully"
        }), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Patient cannot be deleted because related records exist"
        }), 409
