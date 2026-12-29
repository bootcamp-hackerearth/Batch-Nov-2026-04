from flask import Flask
from config import Config
from extensions import db
from routes.fhir import fhir_bp
from routes.hl7 import hl7_bp
from routes.health import health_bp
from routes.auth import auth_bp

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(fhir_bp)
    app.register_blueprint(hl7_bp)
    app.register_blueprint(health_bp)
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))
