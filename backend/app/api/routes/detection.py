import logging
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from app.schemas.detection import DetectionResponse, HealthResponse, DetectionResult, BoundingBox, FrontendDetectionResponse
from app.services.inference import run_inference
from app.utils.image import save_uploaded_image, delete_temporary_image

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Detection"])

@router.post("/detect", response_model=FrontendDetectionResponse)
async def detect_helmets(file: UploadFile = File(...)):
    """
    Detect helmets in an uploaded image.
    
    Args:
        file (UploadFile): The image file to process
        
    Returns:
        FrontendDetectionResponse: Detection results with frontend-compatible format
        
    Raises:
        HTTPException: If file upload or processing fails
    """
    temp_file_path: Path = None
    
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image file.")
        
        # Get file extension
        file_extension = Path(file.filename).suffix if file.filename else ".jpg"
        
        # Read file content
        file_content = await file.read()
        
        # Save uploaded image temporarily
        temp_file_path = save_uploaded_image(file_content, file_extension)
        
        # Run inference
        detections = run_inference(temp_file_path)
        
        # Return response using the frontend-compatible model
        return FrontendDetectionResponse(
            detections=detections,
            inference_time=150.0,  # Hardcoded for now - should be replaced with actual timing
            model_name="YOLOv8",
            total_objects=len(detections)
        )
        
    except Exception as e:
        logger.error(f"Detection failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")
        
    finally:
        # Clean up temporary file
        if temp_file_path and temp_file_path.exists():
            delete_temporary_image(temp_file_path)

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify the service is running.
    
    Returns:
        HealthResponse: Service health status
    """
    return HealthResponse(status="healthy")