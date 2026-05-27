import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY     = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    FLASK_ENV      = os.getenv("FLASK_ENV", "development")
    DEBUG          = FLASK_ENV == "development"

    DB_HOST        = os.getenv("DB_HOST", "localhost")
    DB_PORT        = os.getenv("DB_PORT", "3306")
    DB_NAME        = os.getenv("DB_NAME", "procrastination_db")
    DB_USER        = os.getenv("DB_USER", "root")
    DB_PASSWORD    = os.getenv("DB_PASSWORD", "")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{os.getenv('DB_USER','root')}:{quote_plus(os.getenv('DB_PASSWORD',''))}@{os.getenv('DB_HOST','localhost')}:{os.getenv('DB_PORT','3306')}/{os.getenv('DB_NAME','procrastination_db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    LOG_DIR  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend", "logs")
    LOG_FILE = os.path.join(LOG_DIR, "app.log")