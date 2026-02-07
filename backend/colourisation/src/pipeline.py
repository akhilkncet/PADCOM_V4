"""
PADCOM - Complete Colorization Pipeline
Medical-safe chest X-ray colorization orchestration

PIPELINE STEPS (NON-NEGOTIABLE):
1. Preprocessing: Normalize + Resize
2. Lung Segmentation: Restrict colorization region
3. Detection: Generate probability map
4. Colorization: Apply color overlay with alpha blending
5. Visualization: Display with legend and disclaimer
"""

import numpy as np
import cv2
from pathlib import Path
from typing import Optional, Tuple, Dict
import logging

from .preprocessing import XRayPreprocessor
from .segmentation import LungSegmenter
from .detection import ProbabilityMapGenerator
from .colorization import ColorMapper, XRayColorizer
from .utils import XRayVisualizer

logger = logging.getLogger(__name__)


class PADCOMPipeline:
    """
    Complete PADCOM colorization pipeline.
    
    CRITICAL SAFETY FEATURES:
    1. Original grayscale always preserved
    2. Colorization restricted to lung regions only
    3. Probability-based color mapping (discrete bins)
    4. Alpha blending preserves underlying detail
    5. Medical disclaimer always included
    """
    
    def __init__(self,
                 target_size: Tuple[int, int] = (512, 512),
                 segmentation_method: str = 'threshold',
                 detection_method: str = 'intensity',
                 alpha: float = 0.35,
                 model_path: Optional[str] = None):
        """
        Initialize PADCOM pipeline.
        
        Args:
            target_size: Processing size (height, width)
            segmentation_method: 'threshold', 'unet', or 'monai'
            detection_method: 'intensity', 'attention', or 'pneumonia'
            alpha: Color overlay opacity (0.25-0.40)
            model_path: Path to DenseNet model (for pneumonia detection)
        """
        # Validate alpha
        if not (0.25 <= alpha <= 0.40):
            logger.warning(f"Alpha {alpha} outside range [0.25, 0.40], clipping")
            alpha = np.clip(alpha, 0.25, 0.40)
        
        # Initialize components
        self.preprocessor = XRayPreprocessor(target_size=target_size)
        self.segmenter = LungSegmenter(method=segmentation_method)
        self.prob_generator = ProbabilityMapGenerator(
            method=detection_method,
            model_path=model_path
        )
        self.color_mapper = ColorMapper(alpha=alpha)
        self.colorizer = XRayColorizer(color_mapper=self.color_mapper)
        self.visualizer = XRayVisualizer()
        
        self.target_size = target_size
        
        logger.info(f"PADCOM Pipeline initialized | "
                   f"Size: {target_size} | "
                   f"Segmentation: {segmentation_method} | "
                   f"Detection: {detection_method} | "
                   f"Alpha: {alpha}")
        if model_path:
            logger.info(f"Model path: {model_path}")
    
    def process(self, 
                image_path: Path,
                output_dir: Optional[Path] = None,
                save_intermediate: bool = False) -> Dict[str, np.ndarray]:
        """
        Execute complete colorization pipeline.
        
        Args:
            image_path: Path to input X-ray image
            output_dir: Directory for outputs (optional)
            save_intermediate: Save intermediate results
            
        Returns:
            Dictionary with all results:
            - 'original': Original preprocessed grayscale
            - 'lung_mask': Binary lung segmentation
            - 'probability_map': AI-derived probability map
            - 'colorized': Final colorized image
        """
        image_path = Path(image_path)
        
        logger.info("=" * 70)
        logger.info(f"PADCOM Pipeline: {image_path.name}")
        logger.info("=" * 70)
        
        # STEP 1: Preprocessing
        logger.info("\n[STEP 1/5] Preprocessing...")
        grayscale = self.preprocessor.preprocess(image_path)
        
        # STEP 2: Lung Segmentation
        logger.info("\n[STEP 2/5] Lung Segmentation...")
        lung_mask = self.segmenter.segment(grayscale)
        
        # Validate lung mask
        lung_area = np.sum(lung_mask)
        if lung_area < 1000:
            logger.warning(f"Low lung area detected: {lung_area} pixels")
        
        # STEP 3: Probability Map Generation
        logger.info("\n[STEP 3/5] Generating Probability Map...")
        probability_map = self.prob_generator.generate(grayscale, lung_mask)
        
        # STEP 4: Colorization
        logger.info("\n[STEP 4/5] Applying Colorization...")
        colorized = self.colorizer.colorize(
            grayscale_image=grayscale,
            probability_map=probability_map,
            lung_mask=lung_mask,
            preserve_outside_lungs=True
        )
        
        # STEP 5: Visualization
        logger.info("\n[STEP 5/5] Creating Visualization...")
        
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Main visualization
            viz_path = output_dir / f"{image_path.stem}_colorized_full.png"
            self.visualizer.create_full_visualization(
                original_image=grayscale,
                colorized_image=colorized,
                probability_map=probability_map,
                lung_mask=lung_mask,
                output_path=viz_path,
                title=f"PADCOM Analysis: {image_path.name}"
            )
            
            # Save colorized image separately
            colorized_path = output_dir / f"{image_path.stem}_colorized.png"
            cv2.imwrite(str(colorized_path), cv2.cvtColor(colorized, cv2.COLOR_RGB2BGR))
            
            logger.info(f"✓ Visualization saved: {viz_path}")
            logger.info(f"✓ Colorized image saved: {colorized_path}")
            
            # Save intermediate results if requested
            if save_intermediate:
                # Grayscale
                gray_path = output_dir / f"{image_path.stem}_grayscale.png"
                cv2.imwrite(str(gray_path), grayscale.astype(np.uint8))
                
                # Lung mask
                mask_path = output_dir / f"{image_path.stem}_lung_mask.png"
                cv2.imwrite(str(mask_path), lung_mask * 255)
                
                # Probability map (colorized for visualization)
                prob_colored = (plt.cm.jet(probability_map)[:, :, :3] * 255).astype(np.uint8)
                prob_path = output_dir / f"{image_path.stem}_probability.png"
                cv2.imwrite(str(prob_path), cv2.cvtColor(prob_colored, cv2.COLOR_RGB2BGR))
                
                logger.info(f"✓ Intermediate results saved to {output_dir}")
        
        logger.info("\n" + "=" * 70)
        logger.info("Pipeline Complete!")
        logger.info("=" * 70)
        
        # Return all results
        return {
            'original': grayscale,
            'lung_mask': lung_mask,
            'probability_map': probability_map,
            'colorized': colorized
        }
    
    def batch_process(self,
                     input_dir: Path,
                     output_dir: Path,
                     file_pattern: str = "*.jpg",
                     save_intermediate: bool = False):
        """
        Process multiple X-ray images.
        
        Args:
            input_dir: Directory with input images
            output_dir: Directory for outputs
            file_pattern: Glob pattern for input files
            save_intermediate: Save intermediate results
        """
        input_dir = Path(input_dir)
        output_dir = Path(output_dir)
        
        # Find all matching files
        image_files = list(input_dir.glob(file_pattern))
        
        if not image_files:
            logger.warning(f"No files found matching {file_pattern} in {input_dir}")
            return
        
        logger.info(f"Found {len(image_files)} images to process")
        
        # Process each image
        for i, image_path in enumerate(image_files, 1):
            logger.info(f"\n{'='*70}")
            logger.info(f"Processing {i}/{len(image_files)}: {image_path.name}")
            logger.info(f"{'='*70}")
            
            try:
                # Create output subdirectory for this image
                image_output_dir = output_dir / image_path.stem
                
                # Process
                self.process(
                    image_path=image_path,
                    output_dir=image_output_dir,
                    save_intermediate=save_intermediate
                )
                
            except Exception as e:
                logger.error(f"Error processing {image_path.name}: {e}", exc_info=True)
                continue
        
        logger.info(f"\nBatch processing complete! Results in: {output_dir}")


def colorize_xray_complete(image_path: Path,
                          output_dir: Optional[Path] = None,
                          alpha: float = 0.35) -> np.ndarray:
    """
    Convenience function for complete colorization.
    
    Args:
        image_path: Path to X-ray image
        output_dir: Optional output directory
        alpha: Color overlay opacity
        
    Returns:
        Colorized image (RGB)
    """
    pipeline = PADCOMPipeline(alpha=alpha)
    results = pipeline.process(image_path, output_dir)
    return results['colorized']


# Import matplotlib for probability map visualization
import matplotlib.pyplot as plt
