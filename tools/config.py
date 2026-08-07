"""
Configuration module for VisionChallan AI project.

This module handles all project configuration including path definitions
and environment variable loading.
"""

from pathlib import Path
from typing import Final
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Define project root directory
PROJECT_ROOT: Final[Path] = Path(__file__).parent.parent.resolve()

# Read DATASET_ROOT from environment variables
# If not found, default to 'datasets' directory in project root
DATASET_ROOT_STR: str = os.getenv("DATASET_ROOT", str(PROJECT_ROOT / "datasets"))
DATASET_ROOT: Final[Path] = Path(DATASET_ROOT_STR)

# Define all project paths relative to PROJECT_ROOT
NUMBER_PLATE_DATASET: Final[Path] = DATASET_ROOT / "indian number plates"
OUTPUT_DATASET: Final[Path] = PROJECT_ROOT / "datasets" / "numberplate"
GENERATED_IMAGES: Final[Path] = OUTPUT_DATASET / "generated"
GENERATED_LABELS: Final[Path] = OUTPUT_DATASET / "generated"
PREVIEW_IMAGES: Final[Path] = OUTPUT_DATASET / "generated"
FINAL_DATASET: Final[Path] = OUTPUT_DATASET / "final"
MODEL_DIR: Final[Path] = PROJECT_ROOT / "models"
HELMET_MODEL: Final[Path] = MODEL_DIR / "helmet_detector_v1.pt"
PLATE_MODEL: Final[Path] = MODEL_DIR / "plate_detector_v1.pt"
# Create directories automatically if they don't exist
directories_to_create = [
    NUMBER_PLATE_DATASET,
    GENERATED_IMAGES,
    GENERATED_LABELS,
    PREVIEW_IMAGES,
    FINAL_DATASET,
    MODEL_DIR,
]

for directory in directories_to_create:
    directory.mkdir(parents=True, exist_ok=True)