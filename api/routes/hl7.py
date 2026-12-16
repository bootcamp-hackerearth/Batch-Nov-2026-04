from flask import Blueprint, Response, jsonify, request

from database.orm import SessionLocal
from services.hl7_service import process_message


hl7_bp = Blueprint("hl7", __name__)


@hl7_bp.route("/adt", methods=["POST"])
def receive_adt_message():
    raw_message = request.get_data(as_text=True)

    if not raw_message.strip():
        return jsonify({
            "status": "error",
            "message": "HL7 message is empty"
        }), 400

    session = SessionLocal()
    try:
        ack, message, result = process_message(session, raw_message)

        if result == "duplicate":
            return jsonify({
                "status": "duplicate",
                "message": "This HL7 message has already been received and was not processed again."
            }), 409

        if result == "failed":
            return Response(ack, status=400, content_type="text/plain")

        return Response(ack, status=200, content_type="text/plain")
    finally:
        session.close()
