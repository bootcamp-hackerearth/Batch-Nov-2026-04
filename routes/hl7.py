from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError

from extensions import db
from services.hl7_service import (
    process_adt_message,
    DuplicateMessageError
)

hl7_bp = Blueprint("hl7", __name__)


@hl7_bp.route("/hl7/v2/adt", methods=["POST"])
def receive_adt_message():

    raw_message = request.get_data(as_text=True)

    if not raw_message.strip():
        return jsonify({
            "status": "error",
            "message": "HL7 message is empty"
        }), 400

    try:
        result = process_adt_message(raw_message)

        return jsonify({
            "status": "success",
            "message": "HL7 message processed successfully",
            **result
        }), 201

    except DuplicateMessageError as error:
        db.session.rollback()

        return jsonify({
            "status": "duplicate",
            "message": str(error)
        }), 409

    except ValueError as error:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "status": "duplicate",
            "message": "Message or resource already exists"
        }), 409

    except Exception:
        db.session.rollback()

        from flask import current_app
        current_app.logger.exception("HL7 processing failed")

        return jsonify({
            "status": "error",
            "message": "Internal error while processing HL7 message"
        }), 500
