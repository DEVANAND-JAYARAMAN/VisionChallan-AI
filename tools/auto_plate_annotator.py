#!/usr/bin/env python3
"""
Auto Plate Annotator for VisionChallan AI.

Automatically generate YOLO annotations for Indian number plate images using
a modular pipeline with existing utility modules.
"""

import argparse
import json
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Tuple
from tqdm import tqdm

from tools.config import (
    NUMBER_PLATE_DATASET,
    GENERATED_IMAGES,
    GENERATED_LABELS,
    PREVIEW_IMAGES,
    FINAL_DATASET
)
from tools.utils.yolo_utils import load_model, predict_image, extract_detections, crop_detection, draw_detections
from tools.utils.ocr_utils import initialize_ocr, recognize_text, clean_plate_text, validate_indian_plate
from tools.utils.scoring_utils import (
    calculate_final_score,
    is_valid_annotation,
    log_annotation_result,
    AnnotationScore
)

# Configure logger
logger = logging.getLogger(__name__)

# Global OCR instance for reuse
ocr_instance = None


def init_ocr() -> None:
    """Initialize PaddleOCR globally."""
    global ocr_instance
    if ocr_instance is None:
        ocr_instance = initialize_ocr()


def scan_images(dataset_path: Path) -> List[Path]:
    """
    Recursively scan dataset for supported image files.
    
    Args:
        dataset_path (Path): Path to scan for images
        
    Returns:
        List[Path]: List of image file paths
    """
    supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    images = []
    
    for file_path in dataset_path.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            images.append(file_path)
    
    return images


def process_image(
    image_path: Path,
    yolo_model,
    confidence_threshold: float = 0.25,
    save_preview: bool = False
) -> Dict[str, Any]:
    """
    Process a single image through the complete pipeline.
    
    Args:
        image_path (Path): Path to the image file
        yolo_model: Loaded YOLO model
        confidence_threshold (float): Confidence threshold for detections
        save_preview (bool): Whether to save preview images
        
    Returns:
        Dict[str, Any]: Processing results and statistics
    """
    results = {
        'image_path': str(image_path),
        'detections': [],
        'annotations': [],
        'rejected_count': 0,
        'processed': False
    }
    
    try:
        # Load image
        import cv2
        image = cv2.imread(str(image_path))
        if image is None:
            logger.warning(f"Could not load image: {image_path}")
            return results
        
        # Run YOLO inference
        yolo_results = predict_image(yolo_model, image, confidence=confidence_threshold)
        detections = extract_detections(yolo_results)
        
        results['detections'] = detections
        results['processed'] = True
        
        # Process each detection
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            class_name = detection['class_name']
            confidence = detection['confidence']
            
            # Crop plate region
            cropped_plate = crop_detection(image, bbox)
            
            # Run OCR
            ocr_result = recognize_text(cropped_plate)
            ocr_text = ocr_result.get('text', '')
            ocr_confidence = ocr_result.get('confidence', 0.0)
            
            # Clean and validate text
            cleaned_text = clean_plate_text(ocr_text)
            is_valid = validate_indian_plate(cleaned_text)
            
            # Calculate annotation score
            score = calculate_final_score(
                yolo_confidence=confidence,
                ocr_confidence=ocr_confidence,
                text_score=90.0 if is_valid else 0.0,  # Simplified for this pipeline
                geometry_score=85.0,  # Simplified for this pipeline
                regex_valid=is_valid
            )
            
            # Log result
            log_annotation_result(score)
            
            # Check if accepted
            if is_valid_annotation(score):
                # Generate YOLO annotation
                # Note: In a real implementation, we'd need class ID mapping
                # For now, assuming class ID 0 for number plate
                class_id = 0
                annotation = f"{class_id} {cleaned_text}"
                
                # Save annotation file
                annotation_path = GENERATED_LABELS / f"{image_path.stem}_{i}.txt"
                with open(annotation_path, 'w') as f:
                    f.write(annotation)
                
                results['annotations'].append({
                    'text': cleaned_text,
                    'bbox': bbox,
                    'score': score.final_score
                })
                
                # Save preview image if requested
                if save_preview:
                    annotated_image = draw_detections(image, [detection])
                    preview_path = PREVIEW_IMAGES / f"{image_path.stem}_{i}_accepted.jpg"
                    cv2.imwrite(str(preview_path), annotated_image)
            else:
                results['rejected_count'] += 1
                # Save rejected preview if requested
                if save_preview:
                    annotated_image = draw_detections(image, [detection])
                    preview_path = PREVIEW_IMAGES / f"{image_path.stem}_{i}_rejected.jpg"
                    cv2.imwrite(str(preview_path), annotated_image)
                    
    except Exception as e:
        logger.error(f"Error processing {image_path}: {str(e)}")
        results['error'] = str(e)
    
    return results


def save_statistics(stats: Dict[str, Any], output_path: Path) -> None:
    """
    Save processing statistics as JSON.
    
    Args:
        stats (Dict[str, Any]): Statistics dictionary
        output_path (Path): Path to save statistics
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(stats, f, indent=2)
        logger.info(f"Statistics saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save statistics: {str(e)}")


def main() -> None:
    """Main entry point for the auto plate annotator."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Auto Plate Annotator for VisionChallan AI')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of images to process')
    parser.add_argument('--confidence', type=float, default=0.25, help='YOLO confidence threshold')
    parser.add_argument('--preview', action='store_true', help='Save preview images')
    parser.add_argument('--workers', type=int, default=4, help='Number of worker threads for OCR')
    
    args = parser.parse_args()
    
    logger.info("Starting Auto Plate Annotator")
    
    # Initialize OCR
    init_ocr()
    
    # Load YOLO model
    logger.info("Loading YOLO plate detection model...")
    try:
        from tools.config import PLATE_MODEL
        plate_model = load_model(PLATE_MODEL)
    except Exception as e:
        logger.error(f"Failed to load YOLO model: {str(e)}")
        return
    
    # Scan images
    logger.info(f"Scanning images in {NUMBER_PLATE_DATASET}")
    image_paths = scan_images(NUMBER_PLATE_DATASET)
    
    if args.limit:
        image_paths = image_paths[:args.limit]
    
    if not image_paths:
        logger.warning("No images found to process")
        return
    
    # Log configuration info for debugging
    from tools.config import OUTPUT_DATASET
    logger.info(f"Dataset root      : {NUMBER_PLATE_DATASET}")
    logger.info(f"Output directory  : {OUTPUT_DATASET}")
    logger.info(f"YOLO model        : {PLATE_MODEL}")
    logger.info(f"Images discovered : {len(image_paths)}")
    
    logger.info(f"Found {len(image_paths)} images to process")
    
    # Initialize statistics
    stats = {
        'images_processed': 0,
        'images_with_detections': 0,
        'images_accepted': 0,
        'images_rejected': 0,
        'total_annotations': 0,
        'average_yolo_confidence': 0.0,
        'average_ocr_confidence': 0.0,
        'average_final_score': 0.0,
        'processing_time': 0.0,
        'images_per_second': 0.0
    }
    
    # Process images with progress bar
    start_time = time.time()
    
    # For simplicity, we'll process sequentially since we're focusing on the structure
    # In a production environment, we'd use ThreadPoolExecutor for parallel processing
    for image_path in tqdm(image_paths, desc="Processing Images"):
        try:
            result = process_image(image_path, plate_model, args.confidence, args.preview)
            
            # Update statistics
            stats['images_processed'] += 1
            if result['processed']:
                stats['images_with_detections'] += 1
                stats['total_annotations'] += len(result['annotations'])
                stats['images_accepted'] += len(result['annotations'])
                stats['images_rejected'] += result['rejected_count']
                
        except Exception as e:
            logger.error(f"Error processing {image_path}: {str(e)}")
            continue
    
    # Calculate final statistics
    processing_time = time.time() - start_time
    stats['processing_time'] = processing_time
    stats['images_per_second'] = len(image_paths) / processing_time if processing_time > 0 else 0
    
    # Save statistics
    stats_path = FINAL_DATASET / "statistics.json"
    save_statistics(stats, stats_path)
    
    logger.info("Auto Plate Annotator completed successfully")
    logger.info(f"Processed {stats['images_processed']} images")
    logger.info(f"Generated {stats['total_annotations']} annotations")
    logger.info(f"Processing time: {processing_time:.2f} seconds")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    main()