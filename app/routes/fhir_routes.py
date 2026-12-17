
from flask import Blueprint, jsonify
from app.models import FHIRResource

fhir_bp = Blueprint("fhir", __name__)


# GET ALL FHIR RESOURCES
@fhir_bp.route("/", methods=["GET"])
def get_all_resources():

    resources = FHIRResource.query.all()

    result = []

    for resource in resources:
        result.append({
            "id": resource.id,
            "resource_type": resource.resource_type,
            "resource_id": resource.resource_id,
            "hl7_message_id": resource.hl7_message_id,
            "resource_data": resource.resource_data
        })

    return jsonify(result), 200


# GET RESOURCES BY TYPE
@fhir_bp.route("/<string:resource_type>", methods=["GET"])
def get_resources_by_type(resource_type):

    resources = FHIRResource.query.filter_by(
        resource_type=resource_type.capitalize()
    ).all()

    result = []

    for resource in resources:
        result.append(resource.resource_data)

    return jsonify(result), 200


# GET RESOURCE BY ID
@fhir_bp.route("/<string:resource_type>/<string:resource_id>", methods=["GET"])
def get_resource(resource_type, resource_id):

    resource = FHIRResource.query.filter_by(
        resource_type=resource_type.capitalize(),
        resource_id=resource_id
    ).first()

    if not resource:
        return jsonify({"error": "FHIR resource not found"}), 404

    return jsonify(resource.resource_data), 200
