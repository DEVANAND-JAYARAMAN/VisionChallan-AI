"""
OCR Utilities for VisionChallan AI project.

This module provides reusable OCR utilities specifically for license plate recognition
using PaddleOCR technology.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Union
import logging
import re
import numpy as np
from paddleocr import PaddleOCR

# Configure logging
logger = logging.getLogger(__name__)

# Global OCR instance for singleton pattern
_ocr_instance: Optional[PaddleOCR] = None


def initialize_ocr() -> PaddleOCR:
    """
    Initialize PaddleOCR only once (singleton pattern).
    
    Enables angle classification and uses English language.
    
    Returns:
        PaddleOCR: Initialized PaddleOCR instance
        
    Example:
        >>> ocr = initialize_ocr()
    """
    global _ocr_instance
    
    if _ocr_instance is not None:
        logger.debug("OCR already initialized, returning existing instance")
        return _ocr_instance
    
    logger.info("Initializing PaddleOCR with angle classification and English language")
    
    try:
        # Initialize PaddleOCR with angle classification and English language
        _ocr_instance = PaddleOCR(
            use_angle_cls=True,  # Enable angle classification
            lang='en'            # Use English language
        )
        
        logger.info("PaddleOCR initialized successfully")
        return _ocr_instance
        
    except Exception as e:
        logger.error(f"Failed to initialize PaddleOCR: {str(e)}")
        raise Exception(f"OCR initialization failed: {str(e)}") from e


def recognize_text(image: np.ndarray) -> Dict[str, Any]:
    """
    Perform OCR on a numpy image.
    
    Args:
        image (np.ndarray): Input image as numpy array
        
    Returns:
        Dict[str, Any]: Dictionary containing:
            - text: Recognized text string
            - confidence: OCR confidence score
            - raw_result: Raw OCR result from PaddleOCR
            
    Example:
        >>> result = recognize_text(image_array)
        >>> print(result['text'])
        "TN38AB1234"
    """
    logger.debug(f"Performing OCR on image with shape {image.shape}")
    
    global _ocr_instance
    
    # Initialize OCR if not already done
    if _ocr_instance is None:
        initialize_ocr()
    
    try:
        # Perform OCR
        result = _ocr_instance.ocr(image, det=False, rec=True, cls=True)
        
        # Process the result
        if result and len(result) > 0 and result[0] and len(result[0]) > 0:
            # Get the first result (assuming single image)
            ocr_result = result[0][0]
            
            # Extract text and confidence
            text = ocr_result[1][0] if isinstance(ocr_result[1], list) and len(ocr_result[1]) > 0 else ""
            confidence = ocr_result[1][1] if isinstance(ocr_result[1], list) and len(ocr_result[1]) > 1 else 0.0
            
            processed_result = {
                "text": text,
                "confidence": float(confidence),
                "raw_result": ocr_result
            }
            
            logger.debug(f"OCR completed successfully. Text: '{text}', Confidence: {confidence}")
            return processed_result
        else:
            # Return empty result if no text detected
            empty_result = {
                "text": "",
                "confidence": 0.0,
                "raw_result": None
            }
            logger.debug("No text detected in image")
            return empty_result
            
    except Exception as e:
        logger.error(f"OCR recognition failed: {str(e)}")
        raise Exception(f"OCR recognition failed: {str(e)}") from e


def clean_plate_text(text: str) -> str:
    """
    Remove spaces, hyphens, special characters and convert to uppercase.
    
    Args:
        text (str): Input text to clean
        
    Returns:
        str: Cleaned text in uppercase without spaces, hyphens, or special characters
        
    Example:
        >>> cleaned = clean_plate_text("tn 38-ab 1234")
        >>> print(cleaned)
        "TN38AB1234"
    """
    logger.debug(f"Cleaning plate text: '{text}'")
    
    if not isinstance(text, str):
        logger.warning(f"Input is not a string: {type(text)}")
        return ""
    
    # Remove spaces, hyphens, and special characters
    cleaned = re.sub(r'[^A-Za-z0-9]', '', text)
    
    # Convert to uppercase
    cleaned = cleaned.upper()
    
    logger.debug(f"Cleaned text: '{cleaned}'")
    return cleaned


def validate_indian_plate(text: str) -> bool:
    """
    Validate Indian license plate format.
    
    Supports formats such as:
    - TN38AB1234
    - KL04AM165
    - KA01MK1234
    - MH12DE1433
    
    Args:
        text (str): Text to validate
        
    Returns:
        bool: True if valid Indian plate format, False otherwise
        
    Example:
        >>> is_valid = validate_indian_plate("TN38AB1234")
        >>> print(is_valid)
        True
    """
    logger.debug(f"Validating Indian plate format for: '{text}'")
    
    if not isinstance(text, str):
        logger.warning(f"Input is not a string: {type(text)}")
        return False
    
    # Pattern for Indian license plate formats:
    # - 2 letters (state code)
    # - 2 digits (district code)
    # - 2 letters (optional)
    # - 4-6 digits (number)
    pattern = r'^[A-Z]{2}\d{2}[A-Z]{0,2}\d{4,6}$'
    
    is_valid = bool(re.match(pattern, text))
    
    logger.debug(f"Plate validation result: {is_valid}")
    return is_valid


def calculate_text_score(text: str) -> int:
    """
    Calculate a score between 0 and 100 based on:
    - Length
    - Pattern validity
    - Alphabet placement
    - Digit placement
    
    Args:
        text (str): Text to score
        
    Returns:
        int: Score between 0 and 100
        
    Example:
        >>> score = calculate_text_score("TN38AB1234")
        >>> print(score)
        94
    """
    logger.debug(f"Calculating score for text: '{text}'")
    
    if not isinstance(text, str):
        logger.warning(f"Input is not a string: {type(text)}")
        return 0
    
    score = 0
    
    # Length scoring (max 30 points)
    length = len(text)
    if 6 <= length <= 10:
        score += min(30, (length - 6) * 5)  # 6 chars = 0 points, 10 chars = 20 points
    elif length < 6:
        score += 0  # Too short
    else:
        score += 30  # Max points for long enough text
    
    # Pattern validity scoring (max 40 points)
    if validate_indian_plate(text):
        score += 40  # Valid format
    else:
        # Partial points for having some valid elements
        if re.search(r'[A-Z]{2}\d{2}', text):  # Has state code and district code
            score += 20
        if re.search(r'\d{4,6}', text):  # Has number part
            score += 10
    
    # Alphabet placement scoring (max 20 points)
    # Check if alphabets are in valid positions (first 2 chars should be letters)
    if len(text) >= 2 and text[:2].isalpha():
        score += 10
    if len(text) >= 4 and text[2:4].isalpha():
        score += 10
    
    # Digit placement scoring (max 10 points)
    # Check if digits are in valid positions (district and number parts)
    digit_positions = [i for i, char in enumerate(text) if char.isdigit()]
    if digit_positions:
        # Check if digits are in reasonable positions
        if len(digit_positions) >= 2:
            score += 5
        if len(digit_positions) >= 4:
            score += 5
    
    # Cap score at 100
    final_score = min(100, score)
    
    logger.debug(f"Calculated score: {final_score}")
    return final_score


def calculate_ocr_confidence(result: Dict[str, Any]) -> float:
    """
    Calculate OCR confidence from raw OCR result.
    
    Args:
        result (Dict[str, Any]): Raw OCR result from recognize_text()
        
    Returns:
        float: OCR confidence score between 0.0 and 1.0
        
    Example:
        >>> confidence = calculate_ocr_confidence(ocr_result)
        >>> print(confidence)
        0.96
    """
    logger.debug("Calculating OCR confidence")
    
    if not isinstance(result, dict):
        logger.warning("Invalid result format for confidence calculation")
        return 0.0
    
    confidence = result.get('confidence', 0.0)
    
    # Ensure confidence is in valid range [0.0, 1.0]
    if not isinstance(confidence, (int, float)):
        logger.warning(f"Invalid confidence value: {confidence}")
        return 0.0
    
    clamped_confidence = max(0.0, min(1.0, float(confidence)))
    
    logger.debug(f"OCR confidence: {clamped_confidence}")
    return clamped_confidence


def process_plate_crop(image: np.ndarray) -> Dict[str, Any]:
    """
    Complete pipeline for processing plate crops:
    OCR → Clean Text → Regex Validation → Score
    
    Args:
        image (np.ndarray): Input image crop of a license plate
        
    Returns:
        Dict[str, Any]: Dictionary containing:
            - valid: Boolean indicating if plate is valid
            - text: Recognized text
            - ocr_confidence: OCR confidence score
            - score: Final quality score
            
    Example:
        >>> result = process_plate_crop(cropped_image)
        >>> print(result)
        {
            "valid": True,
            "text": "TN38AB1234",
            "ocr_confidence": 0.96,
            "score": 94
        }
    """
    logger.debug("Processing plate crop through complete pipeline")
    
    try:
        # Step 1: OCR Recognition
        ocr_result = recognize_text(image)
        text = ocr_result.get('text', '')
        ocr_confidence = calculate_ocr_confidence(ocr_result)
        
        # Step 2: Clean Text
        cleaned_text = clean_plate_text(text)
        
        # Step 3: Regex Validation
        is_valid = validate_indian_plate(cleaned_text)
        
        # Step 4: Calculate Score
        score = calculate_text_score(cleaned_text)
        
        # Final result
        result = {
            "valid": is_valid,
            "text": cleaned_text,
            "ocr_confidence": ocr_confidence,
            "score": score
        }
        
        logger.debug(f"Pipeline completed. Result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Plate processing pipeline failed: {str(e)}")
        # Return default result on failure
        return {
            "valid": False,
            "text": "",
            "ocr_confidence": 0.0,
            "score": 0
        }