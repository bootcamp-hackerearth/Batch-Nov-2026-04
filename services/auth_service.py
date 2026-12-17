from datetime import datetime
from functools import wraps
import json

from flask import current_app, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash

from database.models import AccessLog, OAuthClient
from database.orm import SessionLocal


def get_token_serializer():
    """Create the serializer used to sign and verify access tokens."""
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="fhir-access-token"
    )


def get_client_scopes(client):
    """Return the client's scopes as a list."""
    if isinstance(client.scopes, list):
        return client.scopes

    if isinstance(client.scopes, str):
        try:
            scopes = json.loads(client.scopes)

            if isinstance(scopes, list):
                return scopes
        except json.JSONDecodeError:
            return client.scopes.split()

    return []


def create_access_token(client):
    """Create a signed access token for an active client."""
    serializer = get_token_serializer()
    return serializer.dumps({"client_id": client.client_id})


def get_client_from_token(token, session):
    """Validate a token and return its active client."""
    serializer = get_token_serializer()

    try:
        token_data = serializer.loads(
            token,
            max_age=current_app.config["TOKEN_TTL_SECONDS"]
        )
    except (SignatureExpired, BadSignature):
        return None

    client = session.query(OAuthClient).filter_by(
        client_id=token_data.get("client_id"),
        active=True
    ).first()

    return client


def log_access(session, client_id, scope_checked, status_code):
    """Save an API access record without storing clinical information."""
    access_log = AccessLog(
        client_id=client_id,
        method=request.method,
        path=request.path,
        scope_checked=scope_checked,
        status_code=status_code,
        at=datetime.utcnow()
    )
    session.add(access_log)
    session.commit()


def require_scope(required_scope):
    """Protect an API route by checking its bearer token and required scope."""
    def decorator(view_function):
        @wraps(view_function)
        def decorated_function(*args, **kwargs):
            authorization = request.headers.get("Authorization", "")
            token = None

            if authorization.startswith("Bearer "):
                token = authorization.split(" ", 1)[1].strip()

            session = SessionLocal()
            client_id = None

            try:
                client = get_client_from_token(token, session) if token else None

                if client is None:
                    log_access(session, None, required_scope, 401)
                    return jsonify({
                        "resourceType": "OperationOutcome",
                        "issue": [{
                            "severity": "error",
                            "code": "login",
                            "diagnostics": "A valid, unexpired bearer token is required."
                        }]
                    }), 401

                client_id = client.client_id
                client_scopes = get_client_scopes(client)

                if required_scope not in client_scopes:
                    log_access(session, client_id, required_scope, 403)
                    return jsonify({
                        "resourceType": "OperationOutcome",
                        "issue": [{
                            "severity": "error",
                            "code": "forbidden",
                            "diagnostics": "The client does not have the required scope."
                        }]
                    }), 403

                log_access(session, client_id, required_scope, 200)
            finally:
                session.close()

            return view_function(*args, **kwargs)

        return decorated_function
    return decorator


def verify_client_credentials(client_id, client_secret, session):
    """Check the client ID, hashed secret, and active status."""
    client = session.query(OAuthClient).filter_by(
        client_id=client_id,
        active=True
    ).first()

    if client is None or not client.secret_hash:
        return None

    if not check_password_hash(client.secret_hash, client_secret):
        return None

    return client
