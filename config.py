import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "fhir_gateway")
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"

    SENDER_TIMEZONES = {
        "HOSPITAL": os.getenv("HOSPITAL_TIMEZONE", "+05:30"),
    }

    SECRET_KEY = os.getenv("SECRET_KEY")
    TOKEN_TTL_SECONDS = 900
    
