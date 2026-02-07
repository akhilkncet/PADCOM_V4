"""
PADCOM - Pneumonia Detection and Colorization Demo
Uses DenseNet model to detect pneumonia and colorize affected regions
"""

import sys
from pathlib import Path
import logging
import numpy as np
import cv2
import matplotlib.pyplot as plt

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src import PADCOMPipeline


def process_single_image(image_path: Path, output_dir: Path = None):
    """
    Process a single X-ray image with pneumonia detection.
    
    Args:
        image_path: Path to input X-ray
        output_dir: Output directory (optional)
    """
    if not image_path.exists():
        print(f"❌ ERROR: Image not found: {image_path}")
        return False
    
    print(f"\n{'='*80}")
    print(f" Processing: {image_path.name}")
    print(f"{'='*80}\n")
    
    # Path to DenseNet model
    model_path = Path("densenet_pneumonia_classifier.h5")
    
    if not model_path.exists():
        print(f"❌ ERROR: DenseNet model not found: {model_path}")
        print("   Please ensure densenet_pneumonia_classifier.h5 is in the project root")
        return False
    
    print(f"✓ DenseNet model found: {model_path}")
    
    # Initialize pipeline with pneumonia detection
    pipeline = PADCOMPipeline(
        target_size=(512, 512),
        segmentation_method='threshold',
        detection_method='pneumonia',
        alpha=0.35,
        model_path=str(model_path)
    )
    
    # Set output directory
    if output_dir is None:
        output_dir = Path("data/colorized") / image_path.stem
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Output directory: {output_dir}\n")
    
    # Process image
    try:
        results = pipeline.process(
            image_path=image_path,
            output_dir=output_dir,
            save_intermediate=True
        )
        
        # Print summary
        print("\n" + "=" * 80)
        print(" " * 30 + "PROCESSING SUMMARY")
        print("=" * 80)
        print(f"\n✓ Original image shape: {results['original'].shape}")
        print(f"✓ Lung mask coverage: {(results['lung_mask'].sum() / results['lung_mask'].size * 100):.1f}%")
        print(f"✓ Probability range: [{results['probability_map'].min():.3f}, {results['probability_map'].max():.3f}]")
        print(f"✓ Mean probability: {results['probability_map'].mean():.3f}")
        print(f"✓ High-risk regions (>0.6): {(results['probability_map'] > 0.6).sum() / results['probability_map'].size * 100:.1f}%")
        print(f"✓ Colorized output shape: {results['colorized'].shape}")
        
        print(f"\n📁 All outputs saved to: {output_dir}")
        print("\nGenerated files:")
        print(f"  • {image_path.stem}_colorized_full.png - Complete visualization with legend")
        print(f"  • {image_path.stem}_colorized.png - Colorized X-ray")
        print(f"  • {image_path.stem}_grayscale.png - Preprocessed grayscale")
        print(f"  • {image_path.stem}_lung_mask.png - Lung segmentation")
        print(f"  • {image_path.stem}_probability.png - Pneumonia probability map")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR during processing: {e}")
        import traceback
        traceback.print_exc()
        return False


def batch_process_directory(input_dir: Path, output_base: Path = None):
    """
    Process all X-ray images in a directory.
    
    Args:
        input_dir: Directory containing X-ray images
        output_base: Base output directory
    """
    if not input_dir.exists():
        print(f"❌ ERROR: Input directory not found: {input_dir}")
        return
    
    # Find all image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff']
    image_files = []
    for ext in image_extensions:
        image_files.extend(input_dir.glob(f'*{ext}'))
        image_files.extend(input_dir.glob(f'*{ext.upper()}'))
    
    if not image_files:
        print(f"❌ No image files found in {input_dir}")
        return
    
    print(f"\n{'='*80}")
    print(f" Batch Processing: {len(image_files)} images")
    print(f"{'='*80}\n")
    
    if output_base is None:
        output_base = Path("data/colorized")
    
    success_count = 0
    for idx, img_path in enumerate(image_files, 1):
        print(f"\n[{idx}/{len(image_files)}] Processing: {img_path.name}")
        output_dir = output_base / img_path.stem
        
        if process_single_image(img_path, output_dir):
            success_count += 1
    
    print(f"\n{'='*80}")
    print(f" Batch Complete: {success_count}/{len(image_files)} successful")
    print(f"{'='*80}\n")


def main():
    """Main entry point."""
    
    print("\n" + "=" * 80)
    print(" " * 15 + "PADCOM PNEUMONIA DETECTION & COLORIZATION")
    print(" " * 12 + "Medical-Safe Chest X-ray Analysis with DenseNet")
    print("=" * 80 + "\n")
    
    # Check for example images
    test_images = []
    
    # Look for sample images
    sample_paths = [
        Path("chest_normal.jpg"),
        Path("chest_pneumonia.jpg"),
        Path("data/raw")
    ]
    
    for path in sample_paths:
        if path.is_file():
            test_images.append(path)
        elif path.is_dir() and path.exists():
            # Check if directory has images
            exts = ['.jpg', '.jpeg', '.png']
            for ext in exts:
                test_images.extend(list(path.glob(f'*{ext}')))
    
    if not test_images:
        print("⚠️  No test images found. Please provide:")
        print("   • chest_normal.jpg or chest_pneumonia.jpg in project root")
        print("   • Or images in data/raw/ directory")
        print("\nUsage:")
        print("   python pneumonia_colorize.py <image_path>")
        print("   python pneumonia_colorize.py --batch <directory>")
        return 1
    
    # Use command line argument if provided
    if len(sys.argv) > 1:
        if sys.argv[1] == '--batch' and len(sys.argv) > 2:
            input_dir = Path(sys.argv[2])
            batch_process_directory(input_dir)
        else:
            image_path = Path(sys.argv[1])
            process_single_image(image_path)
    else:
        # Process first found image
        print(f"Found {len(test_images)} test image(s).")
        print(f"Processing: {test_images[0]}\n")
        process_single_image(test_images[0])
    
    print("\n" + "=" * 80)
    print(" " * 25 + "MEDICAL SAFETY NOTICE")
    print("=" * 80)
    print("""
⚠️  IMPORTANT DISCLAIMER:

Colour overlay represents AI-derived PNEUMONIA RISK estimation.
It does NOT represent real tissue colour or definitive diagnosis.

✓ DenseNet model provides probability-based detection
✓ Grad-CAM visualization highlights suspicious regions
✓ Colorization shows risk levels (blue=low, red=high)
✓ Grayscale image remains the primary diagnostic reference

This tool is intended for:
  • Educational purposes
  • Research and development
  • Visual interpretation assistance
  • NOT for clinical diagnosis without expert review

Always consult qualified medical professionals for diagnosis.
""")
    print("=" * 80 + "\n")
    
    return 0


if __name__ == '__main__':
    exit(main())
