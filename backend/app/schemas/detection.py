from pydantic import BaseModel
from typing import List, Optional

class BoundingBox(BaseModel):
    """Bounding box coordinates"""
    x1: int
    y1: int
    x2: int
    y2: int

class DetectionResult(BaseModel):
    """Individual detection result"""
    class_name: str
    confidence: float
    bounding_box: BoundingBox

class DetectionResponse(BaseModel):
    """Response model for detection results"""
    success: bool
    detections: List[DetectionResult]

# New response model that matches frontend expectations
class FrontendDetectionResponse(BaseModel):
    """Response model that matches frontend expectations"""
    detections: List[DetectionResult]
    inference_time: float
    model_name: str
    total_objects: int

class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
