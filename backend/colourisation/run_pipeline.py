"""
PADCOM - Complete Pipeline Demo
Demonstrates the full medical-safe colorization pipeline
"""

import sys
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src import PADCOMPipeline


def main():
    """Run the complete PADCOM pipeline demo."""
    
    print("\n" + "=" * 80)
    print(" " * 20 + "PADCOM COLORIZATION PIPELINE")
    print(" " * 15 + "Medical-Safe Chest X-ray Colorization")
    print("=" * 80 + "\n")
    
    # Check for input image
    input_image = Path("chest_normal.jpg")
    
    if not input_image.exists():
        print(f"❌ ERROR: Input image not found: {input_image}")
        print("\nPlease ensure 'chest_normal.jpg' exists in the project directory.")
        return 1
    
    print(f"✓ Input image found: {input_image}")
    print(f"  Size: {input_image.stat().st_size / 1024:.1f} KB\n")
    
    # Initialize pipeline
    print("Initializing PADCOM Pipeline...")
    print("  • Target size: 512x512")
    print("  • Segmentation: threshold-based (Otsu)")
    print("  • Detection: DenseNet pneumonia model")
    print("  • Color overlay alpha: 0.35")
    print()
    
    # Path to DenseNet model
    model_path = Path("densenet_pneumonia_classifier.h5")
    
    if not model_path.exists():
        print(f"⚠️  WARNING: DenseNet model not found: {model_path}")
        print("   Falling back to intensity-based detection\n")
        detection_method = 'intensity'
        model_path_str = None
    else:
        print(f"✓ DenseNet model found: {model_path}")
        detection_method = 'pneumonia'
        model_path_str = str(model_path)
    
    pipeline = PADCOMPipeline(
        target_size=(512, 512),
        segmentation_method='threshold',
        detection_method=detection_method,
        alpha=0.35,
        model_path=model_path_str
    )
    
    # Set output directory
    output_dir = Path("data/colorized/chest_normal_output")
    
    print(f"Output directory: {output_dir}\n")
    
    # Process image
    try:
        results = pipeline.process(
            image_path=input_image,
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
        print(f"✓ Colorized output shape: {results['colorized'].shape}")
        
        print(f"\n📁 All outputs saved to: {output_dir}")
        print("\nGenerated files:")
        print(f"  • {input_image.stem}_colorized_full.png - Complete visualization with legend")
        print(f"  • {input_image.stem}_colorized.png - Colorized X-ray only")
        print(f"  • {input_image.stem}_grayscale.png - Preprocessed grayscale")
        print(f"  • {input_image.stem}_lung_mask.png - Lung segmentation mask")
        print(f"  • {input_image.stem}_probability.png - AI probability map")
        
        print("\n" + "=" * 80)
        print(" " * 25 + "MEDICAL SAFETY NOTICE")
        print("=" * 80)
        print("""
⚠️  IMPORTANT DISCLAIMER:

Colour overlay represents AI-derived risk estimation and visual interpretation.
It does NOT represent real tissue colour or anatomical reconstruction.

✓ Grayscale image remains the primary diagnostic reference
✓ Colorization restricted to lung regions only
✓ Probability-based discrete color mapping
✓ Alpha blending preserves underlying detail

This tool is intended for:
  • Clinical decision support (visual aid only)
  • Patient explanation and education
  • Research and interpretability purposes
        """)
        print("=" * 80 + "\n")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: Pipeline failed: {e}")
        logging.exception("Pipeline error details:")
        return 1


if __name__ == "__main__":
    sys.exit(main())
