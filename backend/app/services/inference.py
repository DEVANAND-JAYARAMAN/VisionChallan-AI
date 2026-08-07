import logging
import tempfile
import os
import time
from pathlib import Path
from typing import List

from ultralytics import YOLO
from PIL import Image

from app.models.helmet_detector import get_model
from app.schemas.detection import DetectionResult, BoundingBox

logger = logging.getLogger(__name__)

def run_inference(image_path: Path) -> List[DetectionResult]:
    """
    Run YOLO inference on the provided image.
    
    Args:
        image_path (Path): Path to the image file
        
    Returns:
        List[DetectionResult]: List of detection results
        
    Raises:
        RuntimeError: If inference fails
    """
    try:
        # Get the loaded model
        model: YOLO = get_model()
        
        # Run inference
        start_time = time.time()
        results = model(image_path, conf=0.25)  # Using confidence threshold of 0.25
        end_time = time.time()
        
        inference_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        detections = []
        
        # Process results
        for result in results:
            boxes = result.boxes
            
            if boxes is not None:
                for i, box in enumerate(boxes):
                    # Get class name
                    class_id = int(box.cls)
                    class_name = result.names[class_id] if class_id < len(result.names) else f"class_{class_id}"
                    
                    # Get confidence
                    confidence = float(box.conf)
                    
                    # Get bounding box coordinates
                    coords = box.xyxy[0]  # xyxy format: [x1, y1, x2, y2]
                    x1, y1, x2, y2 = map(int, coords)
                    
                    # Create detection result
                    detection = DetectionResult(
                        class_name=class_name,
                        confidence=confidence,
                        bounding_box=BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)
                    )
                    
                    detections.append(detection)
        
        logger.info(f"Inference completed. Found {len(detections)} detections in {inference_time:.2f}ms.")
        # Store inference time in a global variable or return it somehow
        return detections
        
    except Exception as e:
        logger.error(f"Inference failed: {str(e)}")
        raise RuntimeError(f"Inference failed: {str(e)}") from e
