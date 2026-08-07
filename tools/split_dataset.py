#!/usr/bin/env python3
"""
Dataset Splitter for VisionChallan AI.

Split reviewed annotations into train/validation/test sets with specified ratios.
"""

import argparse
import json
import logging
import random
from pathlib import Path
from typing import List, Tuple
import shutil

from tools.config import (
    FINAL_DATASET,
    ACCEPTED_DIR
)

# Configure logging
logger = logging.getLogger(__name__)

# Split ratios
TRAIN_RATIO = 0.85
VALID_RATIO = 0.08
TEST_RATIO = 0.07

# Expected folder structure
TRAIN_IMAGES = FINAL_DATASET / "train" / "images"
TRAIN_LABELS = FINAL_DATASET / "train" / "labels"
VALID_IMAGES = FINAL_DATASET / "valid" / "images"
VALID_LABELS = FINAL_DATASET / "valid" / "labels"
TEST_IMAGES = FINAL_DATASET / "test" / "images"
TEST_LABELS = FINAL_DATASET / "test" / "labels"


def get_accepted_pairs() -> List[Tuple[Path, Path]]:
    """
    Get all image-label pairs from accepted directory.
    
    Returns:
        List[Tuple[Path, Path]]: List of (image_path, label_path) tuples
    """
    image_files = list(ACCEPTED_DIR.rglob("*.jpg")) + \
                  list(ACCEPTED_DIR.rglob("*.jpeg")) + \
                  list(ACCEPTED_DIR.rglob("*.png")) + \
                  list(ACCEPTED_DIR.rglob("*.bmp"))
    
    pairs = []
    for image_path in image_files:
        # Find corresponding label file
        label_path = ACCEPTED_DIR / f"{image_path.stem}.txt"
        if label_path.exists():
            pairs.append((image_path, label_path))
    
    return pairs


def split_dataset(pairs: List[Tuple[Path, Path]], seed: int = 42) -> Tuple[List[Tuple[Path, Path]], List[Tuple[Path, Path]], List[Tuple[Path, Path]]]:
    """
    Split dataset into train, validation, and test sets.
    
    Args:
        pairs (List[Tuple[Path, Path]]): List of (image_path, label_path) tuples
        seed (int): Random seed for reproducible splits
        
    Returns:
        Tuple[List[Tuple[Path, Path]], List[Tuple[Path, Path]], List[Tuple[Path, Path]]]: 
        (train_pairs, valid_pairs, test_pairs)
    """
    # Shuffle pairs with fixed seed
    random.seed(seed)
    random.shuffle(pairs)
    
    total_count = len(pairs)
    train_end = int(total_count * TRAIN_RATIO)
    valid_end = train_end + int(total_count * VALID_RATIO)
    
    train_pairs = pairs[:train_end]
    valid_pairs = pairs[train_end:valid_end]
    test_pairs = pairs[valid_end:]
    
    return train_pairs, valid_pairs, test_pairs


def create_directories() -> None:
    """Create all required directories for the split dataset."""
    directories = [
        TRAIN_IMAGES, TRAIN_LABELS,
        VALID_IMAGES, VALID_LABELS,
        TEST_IMAGES, TEST_LABELS
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def copy_pairs(pairs: List[Tuple[Path, Path]], image_dir: Path, label_dir: Path) -> int:
    """
    Copy image-label pairs to specified directories.
    
    Args:
        pairs (List[Tuple[Path, Path]]): List of (image_path, label_path) tuples
        image_dir (Path): Directory to copy images to
        label_dir (Path): Directory to copy labels to
        
    Returns:
        int: Number of pairs copied
    """
    count = 0
    for image_path, label_path in pairs:
        try:
            # Copy image
            image_dest = image_dir / image_path.name
            shutil.copy2(image_path, image_dest)
            
            # Copy label
            label_dest = label_dir / label_path.name
            shutil.copy2(label_path, label_dest)
            
            count += 1
        except Exception as e:
            logger.error(f"Failed to copy {image_path.name}: {str(e)}")
    
    return count


def generate_summary(train_count: int, valid_count: int, test_count: int, total_count: int) -> dict:
    """
    Generate summary statistics for the split dataset.
    
    Args:
        train_count (int): Number of training samples
        valid_count (int): Number of validation samples
        test_count (int): Number of test samples
        total_count (int): Total number of samples
        
    Returns:
        dict: Summary statistics
    """
    return {
        "total_samples": total_count,
        "train_samples": train_count,
        "validation_samples": valid_count,
        "test_samples": test_count,
        "train_ratio": round(TRAIN_RATIO * 100, 1),
        "validation_ratio": round(VALID_RATIO * 100, 1),
        "test_ratio": round(TEST_RATIO * 100, 1),
        "train_percentage": round((train_count / total_count) * 100, 1) if total_count > 0 else 0,
        "validation_percentage": round((valid_count / total_count) * 100, 1) if total_count > 0 else 0,
        "test_percentage": round((test_count / total_count) * 100, 1) if total_count > 0 else 0
    }


def save_summary(summary: dict, output_path: Path) -> None:
    """
    Save summary statistics to JSON file.
    
    Args:
        summary (dict): Summary statistics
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
    """Main entry point for the dataset splitter."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Split reviewed annotations into train/validation/test sets')
    parser.add_argument('--seed', type=int, default=42, help='Random seed for reproducible splits')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of samples to process')
    
    args = parser.parse_args()
    
    logger.info("Starting Dataset Splitting")
    
    # Check if accepted directory exists
    if not ACCEPTED_DIR.exists():
        logger.error(f"Accepted directory does not exist: {ACCEPTED_DIR}")
        return
    
    # Get all accepted image-label pairs
    logger.info("Finding accepted image-label pairs...")
    pairs = get_accepted_pairs()
    
    if args.limit:
        pairs = pairs[:args.limit]
    
    if not pairs:
        logger.warning("No accepted image-label pairs found")
        return
    
    logger.info(f"Found {len(pairs)} accepted image-label pairs")
    
    # Create directories
    logger.info("Creating directories...")
    create_directories()
    
    # Split dataset
    logger.info("Splitting dataset...")
    train_pairs, valid_pairs, test_pairs = split_dataset(pairs, args.seed)
    
    # Copy files to respective directories
    logger.info("Copying files to train set...")
    train_count = copy_pairs(train_pairs, TRAIN_IMAGES, TRAIN_LABELS)
    
    logger.info("Copying files to validation set...")
    valid_count = copy_pairs(valid_pairs, VALID_IMAGES, VALID_LABELS)
    
    logger.info("Copying files to test set...")
    test_count = copy_pairs(test_pairs, TEST_IMAGES, TEST_LABELS)
    
    # Generate and save summary
    total_count = len(pairs)
    summary = generate_summary(train_count, valid_count, test_count, total_count)
    summary_path = FINAL_DATASET / "split_summary.json"
    save_summary(summary, summary_path)
    
    # Print summary
    logger.info("=" * 50)
    logger.info("DATASET SPLIT SUMMARY")
    logger.info("=" * 50)
    logger.info(f"Total samples: {summary['total_samples']}")
    logger.info(f"Training samples: {summary['train_samples']} ({summary['train_percentage']}%)")
    logger.info(f"Validation samples: {summary['validation_samples']} ({summary['validation_percentage']}%)")
    logger.info(f"Test samples: {summary['test_samples']} ({summary['test_percentage']}%)")
    logger.info("=" * 50)
    
    logger.info("Dataset splitting completed successfully")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    main()