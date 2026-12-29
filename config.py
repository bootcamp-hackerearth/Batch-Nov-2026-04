import os
from urllib.parse import quote_plus
from dotenv import load_dotenv # type: ignore

load_dotenv()

class Config:
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "healthcare_interop")

    password = quote_plus(DB_PASSWORD)
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    
    SECRET_KEY = os.getenv("SECRET_KEY", "CHANGE-ME-BEFORE-USE")
    TOKEN_TTL_SECONDS = int(os.getenv("TOKEN_TTL_SECONDS", "900"))
    SENDER_TIMEZONES = {
        "HOSPITAL": os.getenv("HOSPITAL_TIMEZONE", "Asia/Kolkata")
    }
