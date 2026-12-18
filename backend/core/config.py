import os

from dotenv import load_dotenv

load_dotenv()

MODELS_CONFIG = os.getenv("MODELS_CONFIG", "config/models.yaml")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
