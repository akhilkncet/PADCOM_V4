"""
PADCOM - Lung Segmentation Module
Mandatory lung field segmentation for safe colorization

CRITICAL REQUIREMENT:
- Colorization MUST be restricted to lung regions only
- Pixels outside lung mask must remain grayscale

SUPPORTED METHODS:
1. Threshold-based (default, no training required)
2. U-Net based (requires trained model)
3. MONAI-based (requires trained model)
"""

import numpy as np
import cv2
from typing import Tuple, Optional, Union
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class LungSegmenter:
    """
    Segment lung fields from chest X-ray images.
    
    CRITICAL: Ensures colorization only applied to lung regions.
    """
    
    def __init__(self, method: str = 'threshold', 
                 confidence_threshold: float = 0.5,
                 min_lung_area: int = 1000):
        """
        Initialize lung segmenter.
        
        Args:
            method: 'threshold', 'unet', or 'monai'
            confidence_threshold: Minimum confidence for pixels
            min_lung_area: Minimum area for valid lung region (pixels)
        """
        self.method = method
        self.confidence_threshold = confidence_threshold
        self.min_lung_area = min_lung_area
        
        if method == 'unet':
            logger.warning("U-Net segmentation not yet implemented, using threshold")
            self.method = 'threshold'
        elif method == 'monai':
            logger.warning("MONAI segmentation not yet implemented, using threshold")
            self.method = 'threshold'
    
    def segment(self, grayscale_image: np.ndarray) -> np.ndarray:
        """
        Segment lung fields from X-ray.
        
        Args:
            grayscale_image: Preprocessed X-ray (512x512)
            
        Returns:
            Binary lung mask (512x512), 1=lung, 0=background
        """
        if self.method == 'threshold':
            mask = self._threshold_segmentation(grayscale_image)
        elif self.method == 'unet':
            mask = self._unet_segmentation(grayscale_image)
        elif self.method == 'monai':
            mask = self._monai_segmentation(grayscale_image)
        else:
            raise ValueError(f"Unknown segmentation method: {self.method}")
        
        # Post-process mask
        mask = self._post_process_mask(mask)
        
        # Validate mask
        lung_area = np.sum(mask)
        total_area = mask.size
        coverage = lung_area / total_area * 100
        
        logger.info(f"Segmentation complete | Method: {self.method} | "
                   f"Lung area: {lung_area} pixels ({coverage:.1f}%)")
        
        if lung_area < self.min_lung_area:
            logger.warning(f"Lung area {lung_area} < minimum {self.min_lung_area}")
        
        return mask
    
    def _threshold_segmentation(self, image: np.ndarray) -> np.ndarray:
        """
        Threshold-based lung segmentation.
        
        Algorithm:
        1. Apply Otsu's thresholding
        2. Invert (lungs are darker than background)
        3. Morphological operations to clean up
        4. Keep two largest connected components (lungs)
        
        Args:
            image: Grayscale X-ray
            
        Returns:
            Binary lung mask
        """
        # Normalize to uint8
        if image.max() > 255:
            image_norm = (image / image.max() * 255).astype(np.uint8)
        else:
            image_norm = image.astype(np.uint8)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(image_norm, (5, 5), 0)
        
        # Otsu's thresholding
        _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Invert (lungs are darker)
        binary = cv2.bitwise_not(binary)
        
        # Remove small objects
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Fill holes
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Find connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary, connectivity=8)
        
        # Keep two largest components (lungs)
        if num_labels > 2:  # Background + lungs
            # Sort by area (excluding background)
            areas = stats[1:, cv2.CC_STAT_AREA]
            largest_indices = np.argsort(areas)[-2:] + 1  # +1 to account for background
            
            # Create mask with only largest components
            mask = np.zeros_like(binary)
            for idx in largest_indices:
                mask[labels == idx] = 255
        else:
            mask = binary
        
        # Convert to binary (0/1)
        mask = (mask > 0).astype(np.uint8)
        
        logger.debug(f"Threshold segmentation: {num_labels-1} components found")
        
        return mask
    
    def _unet_segmentation(self, image: np.ndarray) -> np.ndarray:
        """
        U-Net based segmentation (placeholder for trained model).
        
        TODO: Implement when trained U-Net model is available
        """
        logger.error("U-Net segmentation not implemented")
        raise NotImplementedError("U-Net segmentation requires trained model")
    
    def _monai_segmentation(self, image: np.ndarray) -> np.ndarray:
        """
        MONAI-based segmentation (placeholder for trained model).
        
        TODO: Implement when MONAI model is available
        """
        logger.error("MONAI segmentation not implemented")
        raise NotImplementedError("MONAI segmentation requires trained model")
    
    def _post_process_mask(self, mask: np.ndarray) -> np.ndarray:
        """
        Post-process segmentation mask.
        
        Operations:
        1. Morphological closing to fill small holes
        2. Morphological opening to remove noise
        3. Border smoothing
        
        Args:
            mask: Raw segmentation mask
            
        Returns:
            Cleaned mask
        """
        # Ensure binary
        mask = (mask > 0).astype(np.uint8)
        
        # Morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        
        # Fill holes
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Remove noise
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        
        # Smooth borders
        mask = cv2.GaussianBlur(mask.astype(np.float32), (9, 9), 0)
        mask = (mask > 0.5).astype(np.uint8)
        
        return mask
    
    def visualize_mask(self, image: np.ndarray, mask: np.ndarray,
                      alpha: float = 0.3) -> np.ndarray:
        """
        Overlay mask on image for visualization.
        
        Args:
            image: Grayscale image
            mask: Binary mask
            alpha: Overlay opacity
            
        Returns:
            RGB image with mask overlay
        """
        # Convert to RGB
        if len(image.shape) == 2:
            image_norm = (image / image.max() * 255).astype(np.uint8)
            image_rgb = cv2.cvtColor(image_norm, cv2.COLOR_GRAY2RGB)
        else:
            image_rgb = image.copy()
        
        # Create colored mask (green)
        colored_mask = np.zeros_like(image_rgb)
        colored_mask[mask == 1] = [0, 255, 0]
        
        # Blend
        overlay = cv2.addWeighted(image_rgb, 1-alpha, colored_mask, alpha, 0)
        
        return overlay


def create_simple_lung_mask(image_shape: Tuple[int, int]) -> np.ndarray:
    """
    Create simple elliptical lung mask for testing.
    
    Args:
        image_shape: (height, width)
        
    Returns:
        Binary lung mask
    """
    h, w = image_shape
    mask = np.zeros((h, w), dtype=np.uint8)
    
    center_y, center_x = h // 2, w // 2
    
    # Left lung (slightly offset)
    cv2.ellipse(mask, (center_x - int(w*0.15), center_y), 
               (int(w*0.2), int(h*0.3)), 0, 0, 360, 1, -1)
    
    # Right lung (slightly offset)
    cv2.ellipse(mask, (center_x + int(w*0.15), center_y), 
               (int(w*0.2), int(h*0.3)), 0, 0, 360, 1, -1)
    
    logger.info(f"Created simple lung mask: {np.sum(mask)} pixels")
    
    return mask


def threshold_based_segmentation(image: np.ndarray,
                                 min_area: int = 1000) -> np.ndarray:
    """
    Convenience function for threshold-based segmentation.
    
    Args:
        image: Preprocessed grayscale X-ray
        min_area: Minimum lung area
        
    Returns:
        Binary lung mask
    """
    segmenter = LungSegmenter(method='threshold', min_lung_area=min_area)
    return segmenter.segment(image)
