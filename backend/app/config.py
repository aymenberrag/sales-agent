import os
from dotenv import load_dotenv

# Load .env from backend root
BASEDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASEDIR, ".env"))


class Config:
    """Base Flask configuration, driven entirely by environment variables."""

    FLASK_ENV = os.environ.get("FLASK_ENV", "development")
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret-change-me")

    # Database
    _db_url = os.environ.get("DATABASE_URL", "sqlite:///sales_agent.db")
    if _db_url.startswith("sqlite:///") and not _db_url.startswith("sqlite:////"):
        # Make relative sqlite paths resolve inside backend/instance/
        db_filename = _db_url.replace("sqlite:///", "")
        instance_dir = os.path.join(BASEDIR, "instance")
        os.makedirs(instance_dir, exist_ok=True)
        _db_url = "sqlite:///" + os.path.join(instance_dir, db_filename)

    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CORS
    FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")

    # AI provider — NEVER exposed to the frontend
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "openrouter")
    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    AI_MODEL = os.environ.get("AI_MODEL", "")
    OPENROUTER_BASE_URL = os.environ.get(
        "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    )


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
