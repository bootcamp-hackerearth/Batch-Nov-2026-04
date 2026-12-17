import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

class Config:

    username = os.getenv("DB_USER", "root")
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    database = os.getenv("DB_NAME", "hl7_fhir_db")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{username}:{password}@{host}:3306/{database}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False