from flask import Flask
from app.extensions import db
from config import Config
from app.routes.hl7_routes import hl7_bp
from app.routes.fhir_routes import fhir_bp
from app.routes.message_routes import message_bp
from app.routes.dashboard_routes import dashboard_bp

def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from app.routes.patient_routes import patient_bp
    from app.routes.encounter_routes import encounter_bp

    app.register_blueprint(patient_bp, url_prefix="/api/patients")
    app.register_blueprint(encounter_bp, url_prefix="/api/encounters")
    app.register_blueprint(hl7_bp, url_prefix="/api/hl7")
    app.register_blueprint(fhir_bp, url_prefix="/api/fhir")
    app.register_blueprint(message_bp, url_prefix="/api/messages")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")

    return app