"""
YOLO Utilities for VisionChallan AI project.

This module centralizes all YOLO-related operations for consistent usage
across backend, training tools, and annotation tools.
"""

from pathlib import Path
from typing import List, Dict, Any, Tuple, Union
import logging
import numpy as np
from ultralytics import YOLO

from tools.config import HELMET_MODEL, PLATE_MODEL

# Configure logging
logger = logging.getLogger(__name__)

def load_model(model_path: Path) -> YOLO:
    """
    Load a YOLO model.
    
    Args:
        model_path (Path): Path to the YOLO model file
        
    Returns:
        YOLO: Loaded YOLO model instance
        
    Raises:
        FileNotFoundError: If the model file does not exist
        Exception: If there's an error loading the model
        
    Example:
        >>> model = load_model(Path("models/helmet_detector_v1.pt"))
    """
    logger.info(f"Loading YOLO model from: {model_path}")
    
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    try:
        model = YOLO(model_path)
        logger.info(f"Successfully loaded YOLO model from: {model_path}")
        return model
    except Exception as e:
        logger.error(f"Failed to load YOLO model from {model_path}: {str(e)}")
        raise Exception(f"Failed to load YOLO model: {str(e)}") from e


def predict_image(
    model: YOLO,
    image: np.ndarray,
    confidence: float = 0.25,
    image_size: int = 1280
) -> Any:
    """
    Run inference on an image using the provided YOLO model.
    
    Args:
        model (YOLO): Loaded YOLO model instance
        image (np.ndarray): Input image as numpy array
        confidence (float): Confidence threshold for detections (default: 0.25)
        image_size (int): Size to resize image for inference (default: 1280)
        
    Returns:
        Any: Raw Ultralytics results from prediction
        
    Example:
        >>> results = predict_image(model, image_array, confidence=0.5)
    """
    logger.debug(f"Running prediction on image with shape {image.shape}")
    
    try:
        results = model.predict(
            source=image,
            conf=confidence,
            imgsz=image_size,
            verbose=False
        )
        logger.debug(f"Prediction completed successfully")
        return results
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        raise Exception(f"Prediction failed: {str(e)}") from e


def extract_detections(results: Any) -> List[Dict[str, Any]]:
    """
    Convert Ultralytics output into a list of dictionaries.
    
    Each dictionary contains:
    - class_id: Integer ID of detected class
    - class_name: String name of detected class
    - confidence: Detection confidence score
    - bbox: Bounding box coordinates [x1, y1, x2, y2]
    
    Args:
        results (Any): Raw Ultralytics results from prediction
        
    Returns:
        List[Dict[str, Any]]: List of detection dictionaries
        
    Example:
        >>> detections = extract_detections(results)
        >>> print(detections[0])
        {
            "class_id": 0,
            "class_name": "license_plate",
            "confidence": 0.92,
            "bbox": [x1, y1, x2, y2]
        }
    """
    logger.debug("Extracting detections from results")
    
    detections = []
    
    # Process the first result (assuming single image prediction)
    if hasattr(results, '__len__') and len(results) > 0:
        result = results[0]
        if hasattr(result, 'boxes') and result.boxes is not None:
            boxes = result.boxes
            
            # Extract class IDs, confidences, and bounding boxes
            classes = boxes.cls.cpu().numpy() if hasattr(boxes, 'cls') else []
            confidences = boxes.conf.cpu().numpy() if hasattr(boxes, 'conf') else []
            bboxes = boxes.xyxy.cpu().numpy() if hasattr(boxes, 'xyxy') else []
            
            # Get class names from the model
            class_names = result.names if hasattr(result, 'names') else {}
            
            # Process each detection
            for i, (class_id, confidence, bbox) in enumerate(zip(classes, confidences, bboxes)):
                class_id_int = int(class_id)
                class_name = class_names.get(class_id_int, f"class_{class_id_int}")
                
                # Convert bbox to [x1, y1, x2, y2] format
                bbox_list = [int(coord) for coord in bbox]
                
                detection = {
                    "class_id": class_id_int,
                    "class_name": class_name,
                    "confidence": float(confidence),
                    "bbox": bbox_list
                }
                
                detections.append(detection)
    
    logger.debug(f"Extracted {len(detections)} detections")
    return detections


def crop_detection(image: np.ndarray, bbox: List[int]) -> np.ndarray:
    """
    Return cropped numpy image based on bounding box coordinates.
    
    Args:
        image (np.ndarray): Original image as numpy array
        bbox (List[int]): Bounding box coordinates [x1, y1, x2, y2]
        
    Returns:
        np.ndarray: Cropped image as numpy array
        
    Example:
        >>> cropped = crop_detection(image, [100, 100, 200, 200])
    """
    logger.debug(f"Cropping image with bbox: {bbox}")
    
    x1, y1, x2, y2 = bbox
    
    # Ensure coordinates are within image bounds
    height, width = image.shape[:2]
    x1 = max(0, min(x1, width))
    y1 = max(0, min(y1, height))
    x2 = max(0, min(x2, width))
    y2 = max(0, min(y2, height))
    
    # Crop the image
    cropped = image[y1:y2, x1:x2]
    
    logger.debug(f"Successfully cropped image to shape: {cropped.shape}")
    return cropped


def normalize_bbox(
    bbox: List[float],
    image_width: int,
    image_height: int
) -> List[float]:
    """
    Return YOLO normalized coordinates.
    
    Args:
        bbox (List[float]): Bounding box coordinates [x1, y1, x2, y2]
        image_width (int): Width of the original image
        image_height (int): Height of the original image
        
    Returns:
        List[float]: Normalized YOLO coordinates [x_center, y_center, width, height]
        
    Example:
        >>> normalized = normalize_bbox([100, 100, 200, 200], 640, 480)
    """
    logger.debug(f"Normalizing bbox {bbox} for image size ({image_width}, {image_height})")
    
    x1, y1, x2, y2 = bbox
    
    # Calculate center coordinates
    x_center = (x1 + x2) / 2.0
    y_center = (y1 + y2) / 2.0
    
    # Calculate width and height
    width = x2 - x1
    height = y2 - y1
    
    # Normalize by image dimensions
    x_center_norm = x_center / image_width
    y_center_norm = y_center / image_height
    width_norm = width / image_width
    height_norm = height / image_height
    
    normalized_coords = [x_center_norm, y_center_norm, width_norm, height_norm]
    
    logger.debug(f"Normalized coordinates: {normalized_coords}")
    return normalized_coords


def generate_yolo_annotation(
    class_id: int,
    bbox: List[float],
    image_width: int,
    image_height: int
) -> str:
    """
    Return a YOLO annotation string.
    
    Args:
        class_id (int): Class ID of the detection
        bbox (List[float]): Bounding box coordinates [x1, y1, x2, y2]
        image_width (int): Width of the original image
        image_height (int): Height of the original image
        
    Returns:
        str: YOLO annotation string in format "class_id x_center y_center width height"
        
    Example:
        >>> annotation = generate_yolo_annotation(0, [100, 100, 200, 200], 640, 480)
        >>> print(annotation)
        "0 0.514 0.433 0.201 0.082"
    """
    logger.debug(f"Generating YOLO annotation for class {class_id}")
    
    # Normalize the bounding box
    normalized_coords = normalize_bbox(bbox, image_width, image_height)
    
    # Format as YOLO annotation string
    annotation = " ".join([str(class_id)] + [f"{coord:.6f}" for coord in normalized_coords])
    
    logger.debug(f"Generated annotation: {annotation}")
    return annotation


def save_annotation(
    output_path: Path,
    annotations: List[str]
) -> None:
    """
    Save YOLO annotations to a text file.
    
    Args:
        output_path (Path): Path to the output annotation file
        annotations (List[str]): List of YOLO annotation strings
        
    Example:
        >>> save_annotation(Path("annotations.txt"), ["0 0.514 0.433 0.201 0.082"])
    """
    logger.debug(f"Saving annotations to: {output_path}")
    
    # Ensure the directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(output_path, 'w') as f:
            for annotation in annotations:
                f.write(annotation + '\n')
        logger.info(f"Successfully saved {len(annotations)} annotations to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save annotations to {output_path}: {str(e)}")
        raise Exception(f"Failed to save annotations: {str(e)}") from e


def draw_detections(
    image: np.ndarray,
    detections: List[Dict[str, Any]]
) -> np.ndarray:
    """
    Draw bounding boxes, labels, and confidence scores on an image.
    
    Args:
        image (np.ndarray): Input image as numpy array
        detections (List[Dict[str, Any]]): List of detection dictionaries
        
    Returns:
        np.ndarray: Image with detections drawn
        
    Example:
        >>> annotated_image = draw_detections(image, detections)
    """
    logger.debug(f"Drawing {len(detections)} detections on image")
    
    # Create a copy of the image to avoid modifying the original
    annotated_image = image.copy()
    
    # Import cv2 only when needed to avoid dependency issues
    try:
        import cv2
        
        # Draw each detection
        for detection in detections:
            class_name = detection.get('class_name', 'unknown')
            confidence = detection.get('confidence', 0.0)
            bbox = detection.get('bbox', [])
            
            if len(bbox) >= 4:
                x1, y1, x2, y2 = bbox
                
                # Draw bounding box
                cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Create label text
                label = f"{class_name} {confidence:.2f}"
                
                # Put label text
                cv2.putText(annotated_image, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
        logger.debug("Successfully drew all detections")
        return annotated_image
        
    except ImportError:
        # If OpenCV is not available, log a warning but continue
        logger.warning("OpenCV not available, skipping drawing operations")
        return annotated_image
    except Exception as e:
        logger.error(f"Error drawing detections: {str(e)}")
        return annotated_image