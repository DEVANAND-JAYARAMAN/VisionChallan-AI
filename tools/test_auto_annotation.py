#!/usr/bin/env python3
"""
Test Runner for VisionChallan AI Auto Annotation Pipeline.

Run the complete annotation pipeline on a small test dataset before processing the full dataset.
"""

import argparse
import json
import logging
import time
from pathlib import Path
from typing import Dict, List, Any
from tqdm import tqdm

from tools.config import (
    DATASET_ROOT,
    GENERATED_IMAGES,
    GENERATED_LABELS,
    PREVIEW_IMAGES
)
from tools.utils.yolo_utils import load_model, predict_image, extract_detections, crop_detection, draw_detections
from tools.utils.ocr_utils import initialize_ocr, recognize_text, clean_plate_text, validate_indian_plate
from tools.utils.scoring_utils import (
    calculate_final_score,
    is_valid_annotation,
    log_annotation_result,
    AnnotationScore
)

# Configure logging
logger = logging.getLogger(__name__)


def init_ocr() -> None:
    """Initialize PaddleOCR globally."""
    initialize_ocr()


def run_complete_pipeline(image_path: Path, yolo_model, confidence_threshold: float = 0.25, 
                         save_preview: bool = True) -> Dict[str, Any]:
    """
    Run the complete annotation pipeline on a single image.
    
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
        'processed': False,
        'processing_time': 0.0
    }
    
    start_time = time.time()
    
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
                text_score=90.0 if is_valid else 0.0,  # Simplified for this test
                geometry_score=85.0,  # Simplified for this test
                regex_valid=is_valid
            )
            
            # Log result
            log_annotation_result(score)
            
            # Check if accepted
            if is_valid_annotation(score):
                # Generate YOLO annotation
                class_id = 0  # Assuming class ID 0 for number plate
                annotation = f"{class_id} {cleaned_text}"
                
                # Save annotation file
                annotation_path = GENERATED_LABELS / f"{image_path.stem}_{i}.txt"
                with open(annotation_path, 'w') as f:
                    f.write(annotation)
                
                results['annotations'].append({
                    'text': cleaned_text,
                    'bbox': bbox,
                    'score': score.final_score,
                    'ocr_confidence': ocr_confidence,
                    'yolo_confidence': confidence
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
    
    results['processing_time'] = time.time() - start_time
    return results


def generate_test_report(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a comprehensive test report from processing results.
    
    Args:
        results (List[Dict[str, Any]]): List of processing results
        
    Returns:
        Dict[str, Any]: Test report with statistics
    """
    total_images = len(results)
    images_with_detections = sum(1 for r in results if r['processed'] and len(r['detections']) > 0)
    images_accepted = sum(len(r['annotations']) for r in results)
    images_rejected = sum(r['rejected_count'] for r in results)
    
    # Calculate averages
    total_processing_time = sum(r['processing_time'] for r in results)
    avg_processing_time = total_processing_time / total_images if total_images > 0 else 0.0
    
    # Collect confidence scores
    all_ocr_confidences = []
    all_yolo_confidences = []
    all_final_scores = []
    
    for result in results:
        if 'annotations' in result:
            for ann in result['annotations']:
                all_ocr_confidences.append(ann['ocr_confidence'])
                all_yolo_confidences.append(ann['yolo_confidence'])
                all_final_scores.append(ann['score'])
    
    avg_ocr_confidence = sum(all_ocr_confidences) / len(all_ocr_confidences) if all_ocr_confidences else 0.0
    avg_yolo_confidence = sum(all_yolo_confidences) / len(all_yolo_confidences) if all_yolo_confidences else 0.0
    avg_final_score = sum(all_final_scores) / len(all_final_scores) if all_final_scores else 0.0
    
    return {
        "test_run": {
            "total_images": total_images,
            "images_with_detections": images_with_detections,
            "images_accepted": images_accepted,
            "images_rejected": images_rejected,
            "acceptance_rate": round((images_accepted / total_images * 100) if total_images > 0 else 0.0, 2),
            "average_ocr_confidence": round(avg_ocr_confidence, 3),
            "average_yolo_confidence": round(avg_yolo_confidence, 3),
            "average_final_score": round(avg_final_score, 2),
            "average_processing_time": round(avg_processing_time, 3),
            "total_processing_time": round(total_processing_time, 3)
        }
    }


def save_test_report(report: Dict[str, Any], output_path: Path) -> None:
    """
    Save test report to JSON file.
    
    Args:
        report (Dict[str, Any]): Test report data
        output_path (Path): Path to save report
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        logger.info(f"Test report saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save test report: {str(e)}")


def main() -> None:
    """Main entry point for the test runner."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Test the complete annotation pipeline on a small dataset')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of images to process')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')
    parser.add_argument('--confidence', type=float, default=0.25, help='YOLO confidence threshold')
    parser.add_argument('--preview', action='store_true', help='Save preview images')
    
    args = parser.parse_args()
    
    # Configure logging level
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    # Use the actual number plate dataset path
    from tools.config import NUMBER_PLATE_DATASET
    TEST_DATASET_PATH = NUMBER_PLATE_DATASET
    logger.info("Starting Test Annotation Pipeline")
    logger.info(f"Test dataset path: {TEST_DATASET_PATH}")
    
    # Initialize OCR
    logger.info("Initializing OCR...")
    init_ocr()
    
    # Load YOLO model
    logger.info("Loading YOLO plate detection model...")
    try:
        from tools.config import PLATE_MODEL
        plate_model = load_model(PLATE_MODEL)
    except Exception as e:
        logger.error(f"Failed to load YOLO model: {str(e)}")
        return
    
    # Find test images
    logger.info("Finding test images...")
    supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    image_files = []
    
    for file_path in TEST_DATASET_PATH.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            image_files.append(file_path)
    
    if args.limit:
        image_files = image_files[:args.limit]
    
    if not image_files:
        logger.warning("No test images found in dataset")
        return
    
    logger.info(f"Found {len(image_files)} test images")
    
    # Process images with progress bar
    logger.info("Processing images...")
    results = []
    start_time = time.time()
    
    for image_path in tqdm(image_files, desc="Processing Test Images"):
        try:
            result = run_complete_pipeline(image_path, plate_model, args.confidence, args.preview)
            results.append(result)
        except Exception as e:
            logger.error(f"Error processing {image_path}: {str(e)}")
            continue
    
    # Calculate final statistics
    processing_time = time.time() - start_time
    
    # Generate and save report
    logger.info("Generating test report...")
    report = generate_test_report(results)
    report_path = GENERATED_LABELS / "test_report.json"
    save_test_report(report, report_path)
    
    # Print summary
    test_run = report['test_run']
    logger.info("=" * 60)
    logger.info("TEST PIPELINE SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Total Images Processed: {test_run['total_images']}")
    logger.info(f"Images With Detections: {test_run['images_with_detections']}")
    logger.info(f"Images Accepted: {test_run['images_accepted']}")
    logger.info(f"Images Rejected: {test_run['images_rejected']}")
    logger.info(f"Acceptance Rate: {test_run['acceptance_rate']}%")
    logger.info(f"Average OCR Confidence: {test_run['average_ocr_confidence']}")
    logger.info(f"Average YOLO Confidence: {test_run['average_yolo_confidence']}")
    logger.info(f"Average Final Score: {test_run['average_final_score']}")
    logger.info(f"Average Processing Time: {test_run['average_processing_time']} seconds")
    logger.info(f"Total Processing Time: {test_run['total_processing_time']} seconds")
    logger.info("=" * 60)
    
    logger.info("Test pipeline completed successfully")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    main()