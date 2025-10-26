# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Azure credentials - MUST be set via environment variables
AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_API_KEY = os.getenv("AZURE_API_KEY")

if not AZURE_ENDPOINT or not AZURE_API_KEY:
    raise ValueError(
        "Missing required environment variables. "
        "Set AZURE_ENDPOINT and AZURE_API_KEY in your .env file or environment."
    )

# Database settings
DB_PATH = os.getenv("DB_PATH", "tokens.db")

# API settings
API_VERSION = "2023-04-01"
MODEL_VERSION = "latest"