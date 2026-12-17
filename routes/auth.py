
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt

from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash

from models import OAuthClient


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/oauth2/token", methods=["POST"])
def generate_token():

    grant_type = request.form.get("grant_type")

    if grant_type != "client_credentials":
        return jsonify({"error": "unsupported_grant_type"}), 400

    auth = request.authorization

    if not auth or not auth.username or not auth.password:
        return jsonify({"error": "invalid_client"}), 401

    client = OAuthClient.query.filter_by(
        client_id=auth.username
    ).first()

    if client is None or not client.active:
        return jsonify({"error": "invalid_client"}), 401

    if not check_password_hash(client.secret_hash, auth.password):
        return jsonify({"error": "invalid_client"}), 401

    now = datetime.now(timezone.utc)

    payload = {
        "sub": client.client_id,
        "scope": " ".join(client.scopes),
        "iat": now,
        "exp": now + timedelta(seconds=900)
    }

    access_token = jwt.encode(
        payload,
        current_app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": 900,
        "scope": payload["scope"]
    }), 200


def require_scope(required_scope):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            auth_header = request.headers.get("Authorization", "")

            if not auth_header.startswith("Bearer "):
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{
                        "severity": "error",
                        "code": "login",
                        "diagnostics": "Missing access token."
                    }]
                }), 401

            token = auth_header.split(" ", 1)[1]

            try:
                payload = jwt.decode(
                    token,
                    current_app.config["SECRET_KEY"],
                    algorithms=["HS256"]
                )
            except jwt.InvalidTokenError:
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{
                        "severity": "error",
                        "code": "login",
                        "diagnostics": "Invalid or expired access token."
                    }]
                }), 401

            token_scopes = payload.get("scope", "").split()

            if required_scope not in token_scopes:
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{
                        "severity": "error",
                        "code": "forbidden",
                        "diagnostics": "Insufficient scope."
                    }]
                }), 403

            return func(*args, **kwargs)

        return wrapper

    return decorator
