from flask import Blueprint, current_app, jsonify, request
from services.auth_service import (
    create_access_token, get_client_scopes, log_access, verify_client_credentials
)

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/oauth2/token", methods=["POST"])
def create_token():
    if request.form.get("grant_type") != "client_credentials":
        return jsonify({"error": "unsupported_grant_type",
                        "error_description": "grant_type must be client_credentials"}), 400

    client_id = request.form.get("client_id")
    client_secret = request.form.get("client_secret")

    
    if not client_id or not client_secret:
        return jsonify({"error": "invalid_client",
                        "error_description": "Client ID and client secret are required"}), 401

    client = verify_client_credentials(client_id, client_secret)
    if client is None:
        log_access(client_id, "oauth2/token", 401)
        return jsonify({"error": "invalid_client"}), 401

    token = create_access_token(client)
    scopes = get_client_scopes(client)
    log_access(client.client_id, "oauth2/token", 200)
    return jsonify({
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": current_app.config["TOKEN_TTL_SECONDS"],
        "scope": " ".join(scopes)
    }), 200
