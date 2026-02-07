"""
PADCOM - Image Preprocessing Module
Mandatory preprocessing steps for medical-safe colorization

CRITICAL STEPS:
1. Normalize grayscale intensity
2. Resize to model input size (512x512)
3. Preserve original for reference
"""

import numpy as np
import cv2
import pydicom
from pathlib import Path
from typing import Tuple, Union, Optional
import logging

logger = logging.getLogger(__name__)


class XRayPreprocessor:
    """
    Preprocess chest X-ray images for colorization pipeline.
    
    MANDATORY STEPS:
    1. Load image (DICOM or standard formats)
    2. Normalize intensity to [0, 255]
    3. Resize to target size (default 512x512)
    4. Store original for reference
    """
    
    def __init__(self, target_size: Tuple[int, int] = (512, 512)):
        """
        Initialize preprocessor.
        
        Args:
            target_size: Target size (height, width)
        """
        self.target_size = target_size
        self.original_image = None
        self.original_size = None
    
    def load_image(self, image_path: Union[str, Path]) -> np.ndarray:
        """
        Load chest X-ray from file.
        
        Supports:
        - DICOM (.dcm)
        - Standard formats (.png, .jpg, .jpeg)
        
        Args:
            image_path: Path to image file
            
        Returns:
            Grayscale image as numpy array
        """
        image_path = Path(image_path)
        
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Load DICOM
        if image_path.suffix.lower() in ['.dcm', '.dicom']:
            logger.info(f"Loading DICOM file: {image_path}")
            ds = pydicom.dcmread(str(image_path))
            image = ds.pixel_array.astype(np.float32)
            
            # Apply DICOM windowing if available
            if hasattr(ds, 'WindowCenter') and hasattr(ds, 'WindowWidth'):
                center = float(ds.WindowCenter)
                width = float(ds.WindowWidth)
                image = self._apply_windowing(image, center, width)
        
        # Load standard image formats
        else:
            logger.info(f"Loading image file: {image_path}")
            image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            
            if image is None:
                raise ValueError(f"Failed to load image: {image_path}")
            
            image = image.astype(np.float32)
        
        # Store original
        self.original_image = image.copy()
        self.original_size = image.shape
        
        logger.info(f"Loaded image: shape={image.shape}, dtype={image.dtype}, "
                   f"range=[{image.min():.1f}, {image.max():.1f}]")
        
        return image
    
    def normalize(self, image: np.ndarray) -> np.ndarray:
        """
        Normalize grayscale intensity to [0, 255].
        
        CRITICAL: Uses percentile-based normalization to handle outliers
        common in medical imaging.
        
        Args:
            image: Input grayscale image
            
        Returns:
            Normalized image in [0, 255]
        """
        # Use 1st and 99th percentile to handle outliers
        p1, p99 = np.percentile(image, (1, 99))
        
        # Clip and normalize
        image_clipped = np.clip(image, p1, p99)
        
        if p99 - p1 > 1e-6:
            normalized = (image_clipped - p1) / (p99 - p1) * 255.0
        else:
            normalized = image_clipped
        
        normalized = np.clip(normalized, 0, 255)
        
        logger.info(f"Normalized: [{p1:.1f}, {p99:.1f}] -> [0, 255]")
        
        return normalized
    
    def resize(self, image: np.ndarray, 
               target_size: Optional[Tuple[int, int]] = None) -> np.ndarray:
        """
        Resize image to target size.
        
        Args:
            image: Input image
            target_size: Target (height, width), uses self.target_size if None
            
        Returns:
            Resized image
        """
        if target_size is None:
            target_size = self.target_size
        
        h, w = target_size
        
        # Use INTER_AREA for downsampling (best for medical images)
        if image.shape[0] > h or image.shape[1] > w:
            interpolation = cv2.INTER_AREA
        else:
            interpolation = cv2.INTER_LINEAR
        
        resized = cv2.resize(image, (w, h), interpolation=interpolation)
        
        logger.info(f"Resized: {image.shape} -> {resized.shape}")
        
        return resized
    
    def preprocess(self, image_path: Union[str, Path]) -> np.ndarray:
        """
        Full preprocessing pipeline.
        
        Steps:
        1. Load image
        2. Normalize intensity
        3. Resize to target size
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed grayscale image (512x512)
        """
        # Load
        image = self.load_image(image_path)
        
        # Normalize
        image = self.normalize(image)
        
        # Resize
        image = self.resize(image)
        
        logger.info(f"Preprocessing complete: {image.shape}, [{image.min():.1f}, {image.max():.1f}]")
        
        return image
    
    def _apply_windowing(self, image: np.ndarray, 
                        center: float, width: float) -> np.ndarray:
        """
        Apply DICOM windowing.
        
        Args:
            image: Raw pixel array
            center: Window center
            width: Window width
            
        Returns:
            Windowed image
        """
        min_val = center - width / 2
        max_val = center + width / 2
        
        windowed = np.clip(image, min_val, max_val)
        
        logger.info(f"Applied windowing: center={center}, width={width}")
        
        return windowed
    
    def get_original(self) -> Optional[np.ndarray]:
        """Get original unprocessed image."""
        return self.original_image
    
    def get_original_size(self) -> Optional[Tuple[int, int]]:
        """Get original image size."""
        return self.original_size


def normalize_intensity(image: np.ndarray) -> np.ndarray:
    """
    Convenience function to normalize grayscale intensity.
    
    Args:
        image: Input grayscale image
        
    Returns:
        Normalized image [0, 255]
    """
    p1, p99 = np.percentile(image, (1, 99))
    image_clipped = np.clip(image, p1, p99)
    
    if p99 - p1 > 1e-6:
        normalized = (image_clipped - p1) / (p99 - p1) * 255.0
    else:
        normalized = image_clipped
    
    return np.clip(normalized, 0, 255)


def resize_image(image: np.ndarray, 
                target_size: Tuple[int, int] = (512, 512)) -> np.ndarray:
    """
    Convenience function to resize image.
    
    Args:
        image: Input image
        target_size: Target (height, width)
        
    Returns:
        Resized image
    """
    h, w = target_size
    
    if image.shape[0] > h or image.shape[1] > w:
        interpolation = cv2.INTER_AREA
    else:
        interpolation = cv2.INTER_LINEAR
    
    return cv2.resize(image, (w, h), interpolation=interpolation)
