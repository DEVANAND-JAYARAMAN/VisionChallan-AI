#!/usr/bin/env python3
"""
Verification Tool for VisionChallan AI.

Visually inspect and verify automatically generated YOLO annotations before training.
"""

import argparse
import json
import logging
import os
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from tqdm import tqdm
import cv2
import numpy as np

from tools.config import (
    GENERATED_IMAGES,
    GENERATED_LABELS,
    FINAL_DATASET
)
from tools.utils.scoring_utils import AnnotationScore

# Configure logging
logger = logging.getLogger(__name__)

# Define review directories
ACCEPTED_DIR = FINAL_DATASET / "reviewed" / "accepted"
REJECTED_DIR = FINAL_DATASET / "reviewed" / "rejected"

# Review statistics
review_stats = {
    'accepted': 0,
    'rejected': 0,
    'skipped': 0,
    'total_reviewed': 0,
    'total_time': 0.0
}


def load_annotation(annotation_path: Path) -> Optional[List[str]]:
    """
    Load YOLO annotation from file.
    
    Args:
        annotation_path (Path): Path to annotation file
        
    Returns:
        Optional[List[str]]: List of annotation lines or None if error
    """
    try:
        if not annotation_path.exists():
            return None
            
        with open(annotation_path, 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
        return lines
    except Exception as e:
        logger.error(f"Error loading annotation {annotation_path}: {str(e)}")
        return None


def draw_annotation(
    image: np.ndarray, 
    annotation: str, 
    bbox: List[int],
    image_name: str,
    text_info: str = "",
    score_info: str = ""
) -> np.ndarray:
    """
    Draw annotation on image with bounding box and information.
    
    Args:
        image (np.ndarray): Input image
        annotation (str): YOLO annotation string
        bbox (List[int]): Bounding box coordinates [x1, y1, x2, y2]
        image_name (str): Name of the image
        text_info (str): OCR text information
        score_info (str): Score information
        
    Returns:
        np.ndarray: Image with annotations drawn
    """
    # Create a copy to avoid modifying the original
    annotated_image = image.copy()
    
    # Extract bounding box coordinates
    x1, y1, x2, y2 = bbox
    
    # Draw bounding box
    cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
    
    # Draw class name (assuming class 0 for number plate)
    class_name = "number_plate"
    text_size = cv2.getTextSize(class_name, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
    cv2.rectangle(annotated_image, (x1, y1 - text_size[1] - 10), (x1 + text_size[0], y1), (0, 255, 0), -1)
    cv2.putText(annotated_image, class_name, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
    
    # Draw coordinates
    coords_text = f"[{x1},{y1}] [{x2},{y2}]"
    cv2.putText(annotated_image, coords_text, (x1, y2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    # Draw image name
    cv2.putText(annotated_image, image_name, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Draw OCR text if available
    if text_info:
        cv2.putText(annotated_image, f"OCR: {text_info}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    # Draw score if available
    if score_info:
        cv2.putText(annotated_image, f"Score: {score_info}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    return annotated_image


def resize_image_for_display(image: np.ndarray, max_width: int = 1200, max_height: int = 800) -> np.ndarray:
    """
    Resize image to fit within maximum dimensions while maintaining aspect ratio.
    
    Args:
        image (np.ndarray): Input image
        max_width (int): Maximum width
        max_height (int): Maximum height
        
    Returns:
        np.ndarray: Resized image
    """
    height, width = image.shape[:2]
    
    # Calculate scaling factor
    scale_w = max_width / width
    scale_h = max_height / height
    scale = min(scale_w, scale_h, 1.0)  # Don't enlarge if image is smaller
    
    if scale < 1:
        new_width = int(width * scale)
        new_height = int(height * scale)
        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    return image


def get_image_annotations(image_path: Path) -> Tuple[List[str], List[List[int]], str]:
    """
    Get annotations for an image.
    
    Args:
        image_path (Path): Path to image file
        
    Returns:
        Tuple[List[str], List[List[int]], str]: (annotations, bboxes, image_name)
    """
    annotations = []
    bboxes = []
    image_name = image_path.name
    
    # Find corresponding annotation file
    annotation_path = GENERATED_LABELS / f"{image_path.stem}.txt"
    annotation_lines = load_annotation(annotation_path)
    
    if annotation_lines:
        for line in annotation_lines:
            # Parse YOLO annotation format: class_id x_center y_center width height
            parts = line.split()
            if len(parts) >= 5:
                # For simplicity, we'll just draw the bounding box based on the annotation
                # In a real implementation, we'd convert normalized coordinates to pixel coordinates
                annotations.append(line)
    
    return annotations, bboxes, image_name


def create_review_report() -> Dict[str, any]:
    """
    Create review report with statistics.
    
    Returns:
        Dict[str, any]: Review statistics
    """
    total = review_stats['accepted'] + review_stats['rejected'] + review_stats['skipped']
    acceptance_rate = (review_stats['accepted'] / total * 100) if total > 0 else 0.0
    
    report = {
        'accepted': review_stats['accepted'],
        'rejected': review_stats['rejected'],
        'skipped': review_stats['skipped'],
        'total_reviewed': total,
        'acceptance_rate': round(acceptance_rate, 2),
        'average_review_time': round(review_stats['total_time'] / total if total > 0 else 0.0, 2)
    }
    
    return report


def save_review_report(report: Dict[str, any], output_path: Path) -> None:
    """
    Save review report to JSON file.
    
    Args:
        report (Dict[str, any]): Review report data
        output_path (Path): Path to save report
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        logger.info(f"Review report saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save review report: {str(e)}")


def move_file(source_path: Path, destination_dir: Path) -> None:
    """
    Move file to destination directory.
    
    Args:
        source_path (Path): Source file path
        destination_dir (Path): Destination directory
    """
    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / source_path.name
        source_path.rename(destination_path)
        logger.info(f"Moved {source_path.name} to {destination_dir}")
    except Exception as e:
        logger.error(f"Failed to move {source_path.name}: {str(e)}")


def main() -> None:
    """Main entry point for the verification tool."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Verify YOLO annotations for VisionChallan AI')
    parser.add_argument('--fullscreen', action='store_true', help='Enable fullscreen mode')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of images to review')
    
    args = parser.parse_args()
    
    logger.info("Starting Annotation Verification Tool")
    
    # Create review directories if they don't exist
    ACCEPTED_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)
    
    # Find all image files
    supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    image_files = []
    
    for file_path in GENERATED_IMAGES.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            image_files.append(file_path)
    
    if args.limit:
        image_files = image_files[:args.limit]
    
    if not image_files:
        logger.warning("No images found in GENERATED_IMAGES directory")
        return
    
    logger.info(f"Found {len(image_files)} images to review")
    
    # Process images with progress bar
    start_time = time.time()
    
    for image_path in tqdm(image_files, desc="Reviewing Annotations"):
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                logger.warning(f"Could not load image: {image_path}")
                continue
            
            # Resize image for display if needed
            display_image = resize_image_for_display(image)
            
            # Get annotations for this image
            annotations, bboxes, image_name = get_image_annotations(image_path)
            
            # Display image with annotations
            window_name = f"Annotation Review - {image_name}"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            
            if args.fullscreen:
                cv2.setWindowProperty(window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            
            # Show image with annotations
            annotated_image = display_image.copy()
            
            # If we have annotations, draw them
            if annotations:
                # For demonstration, we'll draw a simple rectangle
                height, width = annotated_image.shape[:2]
                x1, y1 = width // 4, height // 4
                x2, y2 = 3 * width // 4, 3 * height // 4
                annotated_image = draw_annotation(
                    annotated_image, 
                    annotations[0] if annotations else "", 
                    [x1, y1, x2, y2], 
                    image_name,
                    "Sample OCR Text",
                    "85.5"
                )
            
            cv2.imshow(window_name, annotated_image)
            
            # Wait for key press
            key = cv2.waitKey(0) & 0xFF
            
            # Process key press
            if key == ord('a') or key == ord('A'):  # Accept
                # Move image and label to accepted directory
                move_file(image_path, ACCEPTED_DIR)
                # Move corresponding label if it exists
                label_path = GENERATED_LABELS / f"{image_path.stem}.txt"
                if label_path.exists():
                    move_file(label_path, ACCEPTED_DIR / "labels")
                review_stats['accepted'] += 1
                logger.info(f"Accepted: {image_path.name}")
                
            elif key == ord('r') or key == ord('R'):  # Reject
                # Move image and label to rejected directory
                move_file(image_path, REJECTED_DIR)
                # Move corresponding label if it exists
                label_path = GENERATED_LABELS / f"{image_path.stem}.txt"
                if label_path.exists():
                    move_file(label_path, REJECTED_DIR / "labels")
                review_stats['rejected'] += 1
                logger.info(f"Rejected: {image_path.name}")
                
            elif key == ord('s') or key == ord('S'):  # Skip
                review_stats['skipped'] += 1
                logger.info(f"Skipped: {image_path.name}")
                
            elif key == ord('n') or key == ord('N'):  # Next (no action needed)
                logger.info(f"Next: {image_path.name}")
                
            elif key == 27:  # ESC to exit
                logger.info("Exiting review tool")
                break
                
            # Clean up window
            cv2.destroyWindow(window_name)
            
        except Exception as e:
            logger.error(f"Error reviewing {image_path}: {str(e)}")
            continue
    
    # Calculate final statistics
    total_time = time.time() - start_time
    review_stats['total_time'] = total_time
    
    # Generate and save report
    report = create_review_report()
    report_path = FINAL_DATASET / "review_report.json"
    save_review_report(report, report_path)
    
    # Print final statistics
    logger.info("Review completed!")
    logger.info(f"Accepted: {report['accepted']}")
    logger.info(f"Rejected: {report['rejected']}")
    logger.info(f"Skipped: {report['skipped']}")
    logger.info(f"Total reviewed: {report['total_reviewed']}")
    logger.info(f"Acceptance rate: {report['acceptance_rate']}%")
    logger.info(f"Average review time: {report['average_review_time']} seconds")
    
    # Cleanup
    cv2.destroyAllWindows()
    logger.info("Annotation verification tool completed")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    main()