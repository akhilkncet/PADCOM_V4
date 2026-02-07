"""
PADCOM - Colorizer Module
Apply color overlay to chest X-rays based on probability maps

CRITICAL CONSTRAINTS:
1. Colorization ONLY as overlay, never replaces grayscale
2. Color restricted to lung regions only
3. Grayscale always preserved and viewable
"""

import numpy as np
import cv2
from typing import Tuple, Optional
import logging

from .color_mapping import ColorMapper, validate_probability_map

logger = logging.getLogger(__name__)


class XRayColorizer:
    """
    Apply medically-safe colorization to chest X-rays.
    
    Core Principle: Color represents AI-derived interpretation,
    NOT real tissue color or anatomical reconstruction.
    """
    
    def __init__(self, color_mapper: Optional[ColorMapper] = None):
        """
        Initialize colorizer.
        
        Args:
            color_mapper: ColorMapper instance (uses default if None)
        """
        self.color_mapper = color_mapper if color_mapper else ColorMapper(alpha=0.35)
    
    def colorize(self, 
                 grayscale_image: np.ndarray,
                 probability_map: np.ndarray,
                 lung_mask: np.ndarray,
                 preserve_outside_lungs: bool = True) -> np.ndarray:
        """
        Apply color overlay to chest X-ray.
        
        CRITICAL RULES ENFORCED:
        1. Grayscale image remains primary reference
        2. Color only applied to lung regions
        3. Alpha blending preserves underlying detail
        
        Args:
            grayscale_image: Original preprocessed X-ray (512x512)
            probability_map: Probability map [0, 1] (512x512)
            lung_mask: Binary lung mask (512x512)
            preserve_outside_lungs: Keep outside regions pure grayscale
            
        Returns:
            RGB colorized image (512x512x3)
        """
        # Validate inputs
        if not self._validate_inputs(grayscale_image, probability_map, lung_mask):
            raise ValueError("Input validation failed")
        
        # Normalize grayscale to [0, 255]
        gray_normalized = self._normalize_grayscale(grayscale_image)
        
        # Convert grayscale to RGB
        base_rgb = cv2.cvtColor(gray_normalized.astype(np.uint8), cv2.COLOR_GRAY2RGB)
        
        # Create color map from probability map
        color_map = self.color_mapper.create_color_map(probability_map)
        
        # Apply color ONLY to lung regions
        if preserve_outside_lungs:
            # Create 3-channel mask
            lung_mask_3ch = np.stack([lung_mask] * 3, axis=-1)
            
            # Blend color only within lung regions
            alpha = self.color_mapper.get_alpha()
            colorized = base_rgb.copy()
            
            # Alpha blending: result = (1-alpha)*grayscale + alpha*color
            colorized[lung_mask_3ch == 1] = (
                (1 - alpha) * base_rgb[lung_mask_3ch == 1] +
                alpha * color_map[lung_mask_3ch == 1]
            ).astype(np.uint8)
        else:
            # Apply color to entire image (not recommended)
            alpha = self.color_mapper.get_alpha()
            colorized = ((1 - alpha) * base_rgb + alpha * color_map).astype(np.uint8)
        
        logger.info(f"Colorization complete | Alpha: {alpha:.2f} | "
                   f"Lung coverage: {np.sum(lung_mask)}/{lung_mask.size}")
        
        return colorized
    
    def _validate_inputs(self, 
                        grayscale: np.ndarray,
                        prob_map: np.ndarray,
                        lung_mask: np.ndarray) -> bool:
        """Validate input arrays."""
        # Check shapes match
        if not (grayscale.shape == prob_map.shape == lung_mask.shape):
            logger.error(f"Shape mismatch: gray={grayscale.shape}, "
                        f"prob={prob_map.shape}, mask={lung_mask.shape}")
            return False
        
        # Check 2D
        if len(grayscale.shape) != 2:
            logger.error(f"Inputs must be 2D, got {grayscale.shape}")
            return False
        
        # Validate probability map
        if not validate_probability_map(prob_map):
            return False
        
        # Validate lung mask is binary
        unique_vals = np.unique(lung_mask)
        if not np.all(np.isin(unique_vals, [0, 1])):
            logger.error(f"Lung mask must be binary (0/1), got unique values: {unique_vals}")
            return False
        
        return True
    
    def _normalize_grayscale(self, image: np.ndarray) -> np.ndarray:
        """Normalize grayscale image to [0, 255]."""
        min_val = np.min(image)
        max_val = np.max(image)
        
        if max_val - min_val > 1e-6:
            normalized = (image - min_val) / (max_val - min_val) * 255.0
        else:
            normalized = image
        
        return normalized
    
    def create_side_by_side(self, 
                           grayscale_image: np.ndarray,
                           colorized_image: np.ndarray,
                           spacing: int = 20) -> np.ndarray:
        """
        Create side-by-side comparison: grayscale | colorized.
        
        Args:
            grayscale_image: Original grayscale (2D)
            colorized_image: Colorized result (RGB)
            spacing: Pixels between images
            
        Returns:
            Combined RGB image
        """
        # Convert grayscale to RGB
        gray_normalized = self._normalize_grayscale(grayscale_image)
        gray_rgb = cv2.cvtColor(gray_normalized.astype(np.uint8), cv2.COLOR_GRAY2RGB)
        
        # Create white spacing
        height = gray_rgb.shape[0]
        spacer = np.ones((height, spacing, 3), dtype=np.uint8) * 255
        
        # Concatenate
        combined = np.concatenate([gray_rgb, spacer, colorized_image], axis=1)
        
        return combined
    
    def apply_lung_boundary(self, 
                           colorized_image: np.ndarray,
                           lung_mask: np.ndarray,
                           color: Tuple[int, int, int] = (255, 255, 255),
                           thickness: int = 2) -> np.ndarray:
        """
        Draw lung boundaries on colorized image.
        
        Args:
            colorized_image: RGB colorized image
            lung_mask: Binary lung mask
            color: Boundary color (R, G, B)
            thickness: Line thickness
            
        Returns:
            Image with boundaries drawn
        """
        result = colorized_image.copy()
        
        # Find contours
        contours, _ = cv2.findContours(
            lung_mask.astype(np.uint8), 
            cv2.RETR_EXTERNAL, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Draw contours
        cv2.drawContours(result, contours, -1, color, thickness)
        
        return result


def colorize_xray_safe(grayscale_image: np.ndarray,
                       probability_map: np.ndarray,
                       lung_mask: np.ndarray,
                       alpha: float = 0.35) -> np.ndarray:
    """
    Convenience function for safe X-ray colorization.
    
    Args:
        grayscale_image: Original X-ray
        probability_map: AI-derived probability map [0, 1]
        lung_mask: Binary lung segmentation
        alpha: Overlay opacity (0.25-0.40)
        
    Returns:
        RGB colorized image
    """
    color_mapper = ColorMapper(alpha=alpha)
    colorizer = XRayColorizer(color_mapper=color_mapper)
    
    return colorizer.colorize(
        grayscale_image=grayscale_image,
        probability_map=probability_map,
        lung_mask=lung_mask,
        preserve_outside_lungs=True
    )
