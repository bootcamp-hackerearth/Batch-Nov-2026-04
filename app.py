
import jwt

from flask import Flask, request

from config import Config
from extensions import db

from models import AccessLog

from routes.fhir import fhir_bp
from routes.hl7 import hl7_bp
from routes.health import health_bp
from routes.auth import auth_bp


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(auth_bp)
app.register_blueprint(fhir_bp)
app.register_blueprint(hl7_bp)
app.register_blueprint(health_bp)


@app.after_request
def log_api_access(response):

    client_id = None

    auth_header = request.headers.get("Authorization", "")

    if auth_header.startswith("Bearer "):

        token = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(
                token,
                app.config["SECRET_KEY"],
                algorithms=["HS256"]
            )

            client_id = payload.get("sub")

        except jwt.InvalidTokenError:
            pass

    elif request.authorization:
        client_id = request.authorization.username

    log = AccessLog(
        client_id=client_id,
        method=request.method,
        path=request.path,
        status_code=response.status_code
    )

    db.session.add(log)
    db.session.commit()

    return response


if __name__ == "__main__":
    app.run(debug=True)
