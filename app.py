from flask import Flask

from config import Config
from extensions import db

from routes.fhir import fhir_bp
from routes.hl7 import hl7_bp
from routes.health import health_bp


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(fhir_bp)
app.register_blueprint(hl7_bp)
app.register_blueprint(health_bp)


if __name__ == "__main__":
    app.run(debug=True)
