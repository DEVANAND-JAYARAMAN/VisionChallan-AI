#!/usr/bin/env python3
"""
YOLO YAML Creator for VisionChallan AI.

Automatically generate YOLO data.yaml file for the dataset.
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, Any

from tools.config import FINAL_DATASET

# Configure logging
logger = logging.getLogger(__name__)

# YAML output path
YAML_OUTPUT_PATH = FINAL_DATASET / "data.yaml"

# Expected folder structure
TRAIN_IMAGES = FINAL_DATASET / "train" / "images"
VALID_IMAGES = FINAL_DATASET / "valid" / "images"
TEST_IMAGES = FINAL_DATASET / "test" / "images"


def validate_directories() -> bool:
    """
    Validate that all required directories exist.
    
    Returns:
        bool: True if all directories exist, False otherwise
    """
    required_dirs = [TRAIN_IMAGES, VALID_IMAGES, TEST_IMAGES]
    
    for directory in required_dirs:
        if not directory.exists():
            logger.error(f"Required directory does not exist: {directory}")
            return False
    
    return True


def count_images(directory: Path) -> int:
    """
    Count images in a directory.
    
    Args:
        directory (Path): Directory to count images in
        
    Returns:
        int: Number of images found
    """
    if not directory.exists():
        return 0
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    count = 0
    
    for file_path in directory.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in image_extensions:
            count += 1
    
    return count


def generate_yaml_content() -> Dict[str, Any]:
    """
    Generate the content for data.yaml.
    
    Returns:
        Dict[str, Any]: YAML content as dictionary
    """
    return {
        "path": str(FINAL_DATASET.relative_to(Path.cwd())),
        "train": "train/images",
        "val": "valid/images",
        "test": "test/images",
        "nc": 1,
        "names": {
            "0": "license_plate"
        }
    }


def save_yaml(content: Dict[str, Any], output_path: Path) -> None:
    """
    Save YAML content to file.
    
    Args:
        content (Dict[str, Any]): Content to save
        output_path (Path): Path to save file
    """
    try:
        # Create output directory if needed
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content to file in YAML-like format
        with open(output_path, 'w') as f:
            f.write(f"path: {content['path']}\n")
            f.write(f"train: {content['train']}\n")
            f.write(f"val: {content['val']}\n")
            f.write(f"test: {content['test']}\n")
            f.write(f"nc: {content['nc']}\n")
            f.write("names:\n")
            for key, value in content['names'].items():
                f.write(f"  {key}: {value}\n")
        
        logger.info(f"YAML file saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save YAML file: {str(e)}")


def generate_summary(content: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate summary statistics for the dataset.
    
    Args:
        content (Dict[str, Any]): YAML content
        
    Returns:
        Dict[str, Any]: Summary statistics
    """
    train_count = count_images(TRAIN_IMAGES)
    valid_count = count_images(VALID_IMAGES)
    test_count = count_images(TEST_IMAGES)
    total_count = train_count + valid_count + test_count
    
    return {
        "dataset_path": content["path"],
        "train_images": train_count,
        "validation_images": valid_count,
        "test_images": test_count,
        "total_images": total_count,
        "class_count": content["nc"],
        "class_names": content["names"]
    }


def save_summary(summary: Dict[str, Any], output_path: Path) -> None:
    """
    Save summary statistics to JSON file.
    
    Args:
        summary (Dict[str, Any]): Summary statistics
        output_path (Path): Path to save summary
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(summary, f, indent=2)
        logger.info(f"Summary saved to {output_path}")
    except Exception as e:
        logger.error(f"Failed to save summary: {str(e)}")


def main() -> None:
    """Main entry point for the YAML creator."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Generate YOLO data.yaml file')
    parser.add_argument('--force', action='store_true', help='Overwrite existing YAML file')
    
    args = parser.parse_args()
    
    logger.info("Starting YOLO YAML Creation")
    
    # Check if YAML file already exists
    if YAML_OUTPUT_PATH.exists() and not args.force:
        logger.warning(f"YAML file already exists: {YAML_OUTPUT_PATH}")
        logger.info("Use --force flag to overwrite")
        return
    
    # Validate directories
    logger.info("Validating directories...")
    if not validate_directories():
        logger.error("Directory validation failed")
        return
    
    # Generate YAML content
    logger.info("Generating YAML content...")
    yaml_content = generate_yaml_content()
    
    # Save YAML file
    logger.info("Saving YAML file...")
    save_yaml(yaml_content, YAML_OUTPUT_PATH)
    
    # Generate and save summary
    logger.info("Generating summary...")
    summary = generate_summary(yaml_content)
    summary_path = FINAL_DATASET / "yaml_summary.json"
    save_summary(summary, summary_path)
    
    # Print summary
    logger.info("=" * 50)
    logger.info("DATASET SUMMARY")
    logger.info("=" * 50)
    logger.info(f"Dataset path: {summary['dataset_path']}")
    logger.info(f"Training images: {summary['train_images']}")
    logger.info(f"Validation images: {summary['validation_images']}")
    logger.info(f"Test images: {summary['test_images']}")
    logger.info(f"Total images: {summary['total_images']}")
    logger.info(f"Classes: {summary['class_count']}")
    logger.info(f"Class names: {summary['class_names']}")
    logger.info("=" * 50)
    
    logger.info("YOLO YAML creation completed successfully")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    main()