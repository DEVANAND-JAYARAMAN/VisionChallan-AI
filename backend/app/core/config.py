import os
from pathlib import Path
from typing import Optional

# Get the root directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Define paths
MODEL_PATH = BASE_DIR / "app" / "models" / "helmet_detector_v1.pt"
UPLOADS_DIR = BASE_DIR / "app" / "uploads"

# Create uploads directory if it doesn't exist
UPLOADS_DIR.mkdir(exist_ok=True)

# CORS settings
ALLOWED_ORIGINS = [
    "*",  # In production, replace with specific origins
]

# Application settings
APP_NAME = "VisionChallan AI"
VERSION = "1.0.0"