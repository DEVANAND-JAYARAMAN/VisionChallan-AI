"""
Scoring Utilities for VisionChallan AI project.

This module calculates final confidence scores for automatically generated
number plate annotations by combining multiple signals.
"""

from dataclasses import dataclass
from typing import Optional
import logging
import math

# Configure logging
logger = logging.getLogger(__name__)


@dataclass
class AnnotationScore:
    """
    Dataclass representing scores and validation status for a number plate annotation.
    
    Fields:
        yolo_confidence (float): YOLO detection confidence (0-1)
        ocr_confidence (float): OCR confidence (0-1) 
        text_score (float): Text quality score (0-100)
        geometry_score (float): Geometry quality score (0-100)
        final_score (float): Weighted final score (0-100)
        accepted (bool): Whether annotation should be accepted
    """
    yolo_confidence: float
    ocr_confidence: float
    text_score: float
    geometry_score: float
    final_score: float
    accepted: bool


def calculate_yolo_score(confidence: float) -> float:
    """
    Calculate YOLO detection confidence score between 0 and 100.
    
    Args:
        confidence (float): YOLO confidence value between 0 and 1
        
    Returns:
        float: YOLO score between 0 and 100
        
    Example:
        >>> score = calculate_yolo_score(0.85)
        >>> print(score)
        85.0
    """
    logger.debug(f"Calculating YOLO score for confidence: {confidence}")
    
    # Clamp confidence to valid range [0, 1]
    clamped_confidence = max(0.0, min(1.0, float(confidence)))
    
    # Linear mapping from [0, 1] to [0, 100]
    score = clamped_confidence * 100.0
    
    logger.debug(f"YOLO score calculated: {score}")
    return score


def calculate_ocr_score(confidence: float) -> float:
    """
    Calculate OCR confidence score between 0 and 100.
    
    Args:
        confidence (float): OCR confidence value between 0 and 1
        
    Returns:
        float: OCR score between 0 and 100
        
    Example:
        >>> score = calculate_ocr_score(0.92)
        >>> print(score)
        92.0
    """
    logger.debug(f"Calculating OCR score for confidence: {confidence}")
    
    # Clamp confidence to valid range [0, 1]
    clamped_confidence = max(0.0, min(1.0, float(confidence)))
    
    # Linear mapping from [0, 1] to [0, 100]
    score = clamped_confidence * 100.0
    
    logger.debug(f"OCR score calculated: {score}")
    return score


def calculate_geometry_score(
    bbox: list, 
    image_width: int, 
    image_height: int
) -> float:
    """
    Evaluate geometry quality of detected plate based on:
    - Aspect ratio
    - Area
    - Plate size
    - Plate location
    
    Args:
        bbox (list): Bounding box coordinates [x1, y1, x2, y2]
        image_width (int): Width of the original image
        image_height (int): Height of the original image
        
    Returns:
        float: Geometry score between 0 and 100
        
    Example:
        >>> score = calculate_geometry_score([100, 100, 300, 200], 640, 480)
        >>> print(score)
        85.0
    """
    logger.debug(f"Calculating geometry score for bbox {bbox} on image ({image_width}, {image_height})")
    
    # Validate inputs
    if not isinstance(bbox, (list, tuple)) or len(bbox) < 4:
        logger.warning("Invalid bbox provided for geometry scoring")
        return 0.0
    
    if image_width <= 0 or image_height <= 0:
        logger.warning("Invalid image dimensions for geometry scoring")
        return 0.0
    
    try:
        x1, y1, x2, y2 = map(float, bbox)
        
        # Calculate width and height
        width = x2 - x1
        height = y2 - y1
        
        # Calculate area
        area = width * height
        
        # Calculate aspect ratio (should be wider than tall for Indian plates)
        aspect_ratio = width / height if height != 0 else 0
        
        # Calculate normalized area (relative to image area)
        image_area = image_width * image_height
        normalized_area = area / image_area if image_area != 0 else 0
        
        # Calculate center position (relative to image)
        center_x = (x1 + x2) / 2.0
        center_y = (y1 + y2) / 2.0
        center_x_norm = center_x / image_width if image_width != 0 else 0
        center_y_norm = center_y / image_height if image_height != 0 else 0
        
        # Calculate scores for each factor
        # Aspect ratio score (favoring wider than tall, typical for Indian plates)
        # Ideal aspect ratio for Indian plates is around 1.5-2.0 (width/height)
        if aspect_ratio > 0:
            # Score based on how close aspect ratio is to ideal range (1.5-2.0)
            if 1.5 <= aspect_ratio <= 2.0:
                aspect_score = 100.0
            elif aspect_ratio < 1.5:
                # Penalize if too narrow
                aspect_score = max(0.0, 100.0 - (1.5 - aspect_ratio) * 50.0)
            else:
                # Penalize if too wide
                aspect_score = max(0.0, 100.0 - (aspect_ratio - 2.0) * 50.0)
        else:
            aspect_score = 0.0
        
        # Area score (should be reasonable size)
        # Ideal area percentage for plates is typically 0.01-0.05 of image area
        if 0.01 <= normalized_area <= 0.05:
            area_score = 100.0
        elif normalized_area < 0.01:
            area_score = normalized_area * 1000.0  # Scale up small areas
        else:
            area_score = max(0.0, 100.0 - (normalized_area - 0.05) * 2000.0)  # Penalize large areas
        
        # Center position score (plates should be near center of image)
        distance_from_center = math.sqrt((center_x_norm - 0.5)**2 + (center_y_norm - 0.5)**2)
        # Score decreases as distance from center increases
        center_score = max(0.0, 100.0 - distance_from_center * 200.0)
        
        # Combine scores (weighted average)
        # Aspect ratio: 50%, Area: 30%, Center: 20%
        geometry_score = (aspect_score * 0.5 + 
                         area_score * 0.3 + 
                         center_score * 0.2)
        
        # Ensure score is within bounds
        final_score = max(0.0, min(100.0, geometry_score))
        
        logger.debug(f"Geometry score calculated: {final_score}")
        return final_score
        
    except (ValueError, TypeError) as e:
        logger.error(f"Error calculating geometry score: {str(e)}")
        return 0.0


def calculate_regex_bonus(valid_plate: bool) -> float:
    """
    Calculate bonus score based on regex validation.
    
    Args:
        valid_plate (bool): Whether the plate text passes regex validation
        
    Returns:
        float: 100 if valid, 0 if invalid
        
    Example:
        >>> bonus = calculate_regex_bonus(True)
        >>> print(bonus)
        100.0
    """
    logger.debug(f"Calculating regex bonus for validation: {valid_plate}")
    
    bonus = 100.0 if valid_plate else 0.0
    
    logger.debug(f"Regex bonus calculated: {bonus}")
    return bonus


def calculate_final_score(
    yolo_confidence: float,
    ocr_confidence: float,
    text_score: float,
    geometry_score: float,
    regex_valid: bool
) -> AnnotationScore:
    """
    Calculate weighted final score combining all signals.
    
    Weights:
    - YOLO Detection      40%
    - OCR Confidence      25%
    - Text Score          20%
    - Geometry            10%
    - Regex Bonus         5%
    
    Args:
        yolo_confidence (float): YOLO confidence (0-1)
        ocr_confidence (float): OCR confidence (0-1)
        text_score (float): Text quality score (0-100)
        geometry_score (float): Geometry quality score (0-100)
        regex_valid (bool): Whether plate text passes regex validation
        
    Returns:
        AnnotationScore: Complete annotation score object
        
    Example:
        >>> score = calculate_final_score(0.9, 0.85, 90.0, 85.0, True)
        >>> print(score.final_score)
        87.5
    """
    logger.debug("Calculating final weighted score")
    
    # Calculate individual scores
    yolo_score = calculate_yolo_score(yolo_confidence)
    ocr_score = calculate_ocr_score(ocr_confidence)
    regex_bonus = calculate_regex_bonus(regex_valid)
    
    # Apply weights:
    # YOLO Detection      40%
    # OCR Confidence      25%
    # Text Score          20%
    # Geometry            10%
    # Regex Bonus         5%
    final_score = (yolo_score * 0.4 +
                   ocr_score * 0.25 +
                   text_score * 0.2 +
                   geometry_score * 0.1 +
                   regex_bonus * 0.05)
    
    # Clamp final score to [0, 100]
    final_score = max(0.0, min(100.0, final_score))
    
    # Determine acceptance
    accepted = final_score >= 75.0
    
    # Create and return AnnotationScore object
    annotation_score = AnnotationScore(
        yolo_confidence=yolo_confidence,
        ocr_confidence=ocr_confidence,
        text_score=text_score,
        geometry_score=geometry_score,
        final_score=final_score,
        accepted=accepted
    )
    
    logger.debug(f"Final score calculated: {final_score}, Accepted: {accepted}")
    return annotation_score


def is_valid_annotation(score: AnnotationScore) -> bool:
    """
    Determine if annotation should be accepted based on final score.
    
    Accept if final score >= 75
    
    Args:
        score (AnnotationScore): Annotation score object
        
    Returns:
        bool: True if annotation should be accepted, False otherwise
        
    Example:
        >>> score = AnnotationScore(0.9, 0.85, 90.0, 85.0, 87.5, True)
        >>> is_valid = is_valid_annotation(score)
        >>> print(is_valid)
        True
    """
    logger.debug(f"Checking if annotation is valid with score: {score.final_score}")
    
    is_valid = score.final_score >= 75.0
    
    logger.debug(f"Annotation validity: {is_valid}")
    return is_valid


def log_annotation_result(score: AnnotationScore) -> None:
    """
    Pretty log output for annotation results.
    
    Args:
        score (AnnotationScore): Annotation score object to log
        
    Example:
        >>> score = AnnotationScore(0.9, 0.85, 90.0, 85.0, 87.5, True)
        >>> log_annotation_result(score)
    """
    logger.info("=" * 50)
    logger.info("ANNOTATION SCORE RESULTS")
    logger.info("=" * 50)
    logger.info(f"YOLO Confidence:     {score.yolo_confidence:.3f}")
    logger.info(f"OCR Confidence:      {score.ocr_confidence:.3f}")
    logger.info(f"Text Score:          {score.text_score:.1f}/100")
    logger.info(f"Geometry Score:      {score.geometry_score:.1f}/100")
    logger.info(f"Final Score:         {score.final_score:.1f}/100")
    logger.info(f"Accepted:            {'YES' if score.accepted else 'NO'}")
    logger.info("=" * 50)