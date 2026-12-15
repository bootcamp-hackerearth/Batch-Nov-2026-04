from flask import Blueprint, jsonify

from extensions import db
from models import HL7Message

health_bp = Blueprint("health", __name__)


@health_bp.route("/db-check")
def db_check():
    try:
        count = db.session.query(HL7Message).count()

        return jsonify({
            "status": "success",
            "message": "MySQL connected successfully!",
            "table": "hl7_message",
            "record_count": count
        })

    except Exception:
        db.session.rollback()
        from flask import current_app
        current_app.logger.exception("Database connection failed")

        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 500


@health_bp.route("/health")
def health_check():
    return jsonify({
        "status": "success",
        "message": "Application is running",
        "project": "HC-CP-04"
    })


@health_bp.route("/")
def home():
    return "Welcome to HC-CP-04 Healthcare Interoperability Project!"
