from flask import Flask

from config import Config
from api.routes.patient import patient_bp
from api.routes.encounter import encounter_bp
from api.routes.hl7 import hl7_bp
from api.routes.auth import auth_bp


def create_app(test_config=None):
    app = Flask(__name__)

    
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    app.register_blueprint(patient_bp, url_prefix="/fhir/R4/Patient")
    app.register_blueprint(encounter_bp, url_prefix="/fhir/R4/Encounter")
    app.register_blueprint(hl7_bp, url_prefix="/hl7/v2")
    app.register_blueprint(auth_bp, url_prefix="/oauth2")

    
    return app
