import logging
from pathlib import Path
from typing import Optional

from ultralytics import YOLO

from app.core.config import MODEL_PATH

logger = logging.getLogger(__name__)

# Global variable to hold the loaded model
_model: Optional[YOLO] = None

def load_model() -> YOLO:
    """
    Load the YOLO model once during application startup.
    
    Returns:
        YOLO: The loaded model instance
        
    Raises:
        RuntimeError: If the model file cannot be loaded
    """
    global _model
    
    if _model is not None:
        return _model
    
    try:
        logger.info(f"Loading model from {MODEL_PATH}")
        _model = YOLO(MODEL_PATH)
        logger.info("Model loaded successfully")
        return _model
    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        raise RuntimeError(f"Failed to load model: {str(e)}") from e

def get_model() -> YOLO:
    """
    Get the loaded YOLO model.
    
    Returns:
        YOLO: The loaded model instance
    """
    if _model is None:
        raise RuntimeError("Model not loaded. Call load_model() first.")
    return _model