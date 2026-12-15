
from flask import Flask
from config import Config
from extensions import db

# Import all models before create_all()
from models import (
    HL7Message,
    FHIRPatient,
    FHIREncounter,
    FHIRObservation,
    FHIRMedicationRequest
)

from routes.message_routes import message_bp
from routes.patient_routes import patient_bp
from routes.encounter_routes import encounter_bp
from routes.clinical_routes import clinical_bp


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(message_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(encounter_bp)
    app.register_blueprint(clinical_bp)

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
