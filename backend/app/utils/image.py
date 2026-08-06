import logging
import uuid
from pathlib import Path
from typing import Tuple

from app.core.config import UPLOADS_DIR

logger = logging.getLogger(__name__)

def save_uploaded_image(file_content: bytes, file_extension: str) -> Path:
    """
    Save uploaded image to temporary location.
    
    Args:
        file_content (bytes): Content of the uploaded file
        file_extension (str): File extension (e.g., '.jpg', '.png')
        
    Returns:
        Path: Path to the saved temporary file
        
    Raises:
        RuntimeError: If saving fails
    """
    try:
        # Generate unique filename
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = UPLOADS_DIR / filename
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)
            
        logger.info(f"Saved uploaded image to {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Failed to save uploaded image: {str(e)}")
        raise RuntimeError(f"Failed to save uploaded image: {str(e)}") from e

def delete_temporary_image(file_path: Path) -> None:
    """
    Delete temporary image file after processing.
    
    Args:
        file_path (Path): Path to the temporary file to delete
    """
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted temporary image file: {file_path}")
    except Exception as e:
        logger.error(f"Failed to delete temporary image file {file_path}: {str(e)}")