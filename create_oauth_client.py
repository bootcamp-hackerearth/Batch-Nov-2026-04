
import secrets

from werkzeug.security import generate_password_hash

from app import app
from extensions import db
from models import OAuthClient


with app.app_context():

    client_id = "patient-only-client"

    # Check whether the client already exists
    existing_client = OAuthClient.query.filter_by(
        client_id=client_id
    ).first()

    if existing_client:
        print("OAuth client already exists.")

    else:
        # Generate a random client secret
        client_secret = secrets.token_urlsafe(32)

        # Assign permissions to this client
        client_scopes = [
            "patient/Patient.read"
        ]

        # Hash the secret before storing it
        secret_hash = generate_password_hash(client_secret)

        new_client = OAuthClient(
            client_id=client_id,
            secret_hash=secret_hash,
            scopes=client_scopes,
            active=True
        )

        db.session.add(new_client)
        db.session.commit()

        print("OAuth client created successfully.")
        print("Client ID:", client_id)
        print("Client Secret:", client_secret)
        print("Scopes:", client_scopes)
        print("Save the client secret securely.")
