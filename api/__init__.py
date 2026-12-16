from flask import Flask

from api.routes.patient import patient_bp
from api.routes.encounter import encounter_bp


def create_app():
    app = Flask(__name__)

    app.register_blueprint(
        patient_bp,
        url_prefix="/fhir/R4/Patient"
    )

    app.register_blueprint(
        encounter_bp,
        url_prefix="/fhir/R4/Encounter"
    )

    @app.route("/")
    def home():
        return "Healthcare Interoperability API is running."

    return app
