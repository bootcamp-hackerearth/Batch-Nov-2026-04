from datetime import datetime
from functools import wraps
import json

from flask import current_app, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash

from database.models import AccessLog, OAuthClient
from database.orm import SessionLocal


def verify_client_credentials(client_id, client_secret):
    client = OAuthClient.query.filter_by(client_id=client_id, active=True).first()
    if client is None or not client.secret_hash:
        return None
    return client if check_password_hash(client.secret_hash, client_secret) else None



def log_access(client_id, scope_checked, status_code):
    db.session.add(AccessLog(
        client_id=client_id,
        method=request.method,
        path=request.path,
        scope_checked=scope_checked,
        status_code=status_code,
    ))
    db.session.commit()

def create_access_token(client):
    return get_token_serializer().dumps({"client_id": client.client_id})


def get_token_serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"], salt="fhir-access-token"
    )

def get_client_scopes(client):
    return client.scopes

    
def require_scope(required_scope):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            token = header.split(" ", 1)[1].strip() if header.startswith("Bearer ") else None
            client = get_client_from_token(token)
            if client is None:
                log_access(None, required_scope, 401)
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{"severity": "error", "code": "login",
                               "diagnostics": "A valid, unexpired bearer token is required."}]
                }), 401

            if required_scope not in get_client_scopes(client):
                log_access(client.client_id, required_scope, 403)
                return jsonify({
                    "resourceType": "OperationOutcome",
                    "issue": [{"severity": "error", "code": "forbidden",
                               "diagnostics": "The client does not have the required scope."}]
                }), 403

            log_access(client.client_id, required_scope, 200)
            return view_function(*args, **kwargs)
        return wrapped
    return decorator


def get_client_from_token(token):
    if not token:
        return None
    try:
        data = get_token_serializer().loads(
            token, max_age=current_app.config["TOKEN_TTL_SECONDS"]
        )
    except (SignatureExpired, BadSignature):
        return None
    return OAuthClient.query.filter_by(
        client_id=data.get("client_id"), active=True
    ).first()

