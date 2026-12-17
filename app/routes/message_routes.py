
from flask import Blueprint, jsonify
from app.models import HL7Message

message_bp = Blueprint("messages", __name__)


# GET ALL HL7 MESSAGES
@message_bp.route("/", methods=["GET"])
def get_messages():

    messages = HL7Message.query.order_by(
        HL7Message.id.desc()
    ).all()

    result = []

    for msg in messages:
        result.append({
            "id": msg.id,
            "message_type": msg.message_type,
            "message_control_id": msg.message_control_id,
            "processing_status": msg.processing_status,
            "raw_message": msg.raw_message,
            "received_at": (
                msg.received_at.isoformat()
                if msg.received_at else None
            ),
            "error_message": msg.error_message
        })

    return jsonify(result), 200


# GET ONE HL7 MESSAGE
@message_bp.route("/<int:id>", methods=["GET"])
def get_message(id):

    msg = HL7Message.query.get(id)

    if not msg:
        return jsonify({"error": "HL7 message not found"}), 404

    return jsonify({
        "id": msg.id,
        "message_type": msg.message_type,
        "message_control_id": msg.message_control_id,
        "processing_status": msg.processing_status,
        "raw_message": msg.raw_message,
        "received_at": (
            msg.received_at.isoformat()
            if msg.received_at else None
        ),
        "error_message": msg.error_message
    }), 200



# GET HL7 MESSAGE STATUS BY CONTROL ID
@message_bp.route("/status/<string:control_id>", methods=["GET"])
def get_message_status(control_id):

    msg = HL7Message.query.filter_by(
        message_control_id=control_id
    ).first()

    if not msg:
        return jsonify({
            "error": "HL7 message not found"
        }), 404

    return jsonify({
        "message_control_id": msg.message_control_id,
        "message_type": msg.message_type,
        "processing_status": msg.processing_status,
        "received_at": (
            msg.received_at.isoformat()
            if msg.received_at else None
        ),
        "error_message": msg.error_message
    }), 200
