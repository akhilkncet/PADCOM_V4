"""
PADCOM - Color Mapping Specification
Fixed discrete color bins for probability-based colorization

CRITICAL: These color mappings are FIXED and represent AI-derived risk estimation only
"""

import numpy as np
from typing import List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)


# FIXED COLOR SPECIFICATION (NON-NEGOTIABLE)
COLOR_BINS = [
    {
        'range': (0.0, 0.2),
        'meaning': 'Very Low / Normal',
        'rgb': (0, 102, 204),
        'hex': '#0066CC',
    },
    {
        'range': (0.2, 0.4),
        'meaning': 'Low',
        'rgb': (0, 153, 136),
        'hex': '#009988',
    },
    {
        'range': (0.4, 0.6),
        'meaning': 'Moderate',
        'rgb': (255, 204, 0),
        'hex': '#FFCC00',
    },
    {
        'range': (0.6, 0.8),
        'meaning': 'High',
        'rgb': (255, 102, 0),
        'hex': '#FF6600',
    },
    {
        'range': (0.8, 1.0),
        'meaning': 'Very High',
        'rgb': (204, 0, 0),
        'hex': '#CC0000',
    },
]


class ColorMapper:
    """
    Maps probability values to discrete color bins.
    
    CRITICAL RULES:
    1. Uses discrete bins, not continuous rainbow
    2. Alpha blending only (0.25 - 0.40)
    3. Never fully replaces grayscale pixels
    """
    
    def __init__(self, alpha: float = 0.35):
        """
        Initialize color mapper.
        
        Args:
            alpha: Opacity for color overlay (0.25 - 0.40)
        """
        if not (0.25 <= alpha <= 0.40):
            logger.warning(f"Alpha {alpha} outside recommended range [0.25, 0.40], clipping")
            alpha = np.clip(alpha, 0.25, 0.40)
        
        self.alpha = alpha
        self.color_bins = COLOR_BINS
    
    def map_probability_to_color(self, probability: float) -> Tuple[int, int, int]:
        """
        Map single probability value to RGB color.
        
        Args:
            probability: Value in [0, 1]
            
        Returns:
            RGB tuple (R, G, B) in [0, 255]
        """
        # Ensure probability is in valid range
        probability = np.clip(probability, 0.0, 1.0)
        
        # Find appropriate bin
        for bin_info in self.color_bins:
            min_prob, max_prob = bin_info['range']
            if min_prob <= probability < max_prob:
                return bin_info['rgb']
        
        # Handle edge case: probability == 1.0
        return self.color_bins[-1]['rgb']
    
    def create_color_map(self, probability_map: np.ndarray) -> np.ndarray:
        """
        Create color map from probability map.
        
        Args:
            probability_map: 2D array of probabilities [0, 1]
            
        Returns:
            RGB color map (H, W, 3) with values in [0, 255]
        """
        height, width = probability_map.shape
        color_map = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Vectorized color assignment
        for bin_info in self.color_bins:
            min_prob, max_prob = bin_info['range']
            r, g, b = bin_info['rgb']
            
            # Create mask for this bin
            mask = (probability_map >= min_prob) & (probability_map < max_prob)
            
            # Assign colors
            color_map[mask, 0] = r
            color_map[mask, 1] = g
            color_map[mask, 2] = b
        
        # Handle edge case: probability == 1.0
        mask_max = probability_map >= 1.0
        if np.any(mask_max):
            r, g, b = self.color_bins[-1]['rgb']
            color_map[mask_max, 0] = r
            color_map[mask_max, 1] = g
            color_map[mask_max, 2] = b
        
        return color_map
    
    def get_color_legend(self) -> List[Dict]:
        """
        Get color legend information for visualization.
        
        Returns:
            List of dictionaries with bin information
        """
        return [
            {
                'range': f"{bin_info['range'][0]:.1f} - {bin_info['range'][1]:.1f}",
                'meaning': bin_info['meaning'],
                'rgb': bin_info['rgb'],
                'hex': bin_info['hex'],
            }
            for bin_info in self.color_bins
        ]
    
    def get_alpha(self) -> float:
        """Return current alpha value."""
        return self.alpha


def get_default_colormap() -> ColorMapper:
    """
    Get default color mapper with standard settings.
    
    Returns:
        ColorMapper instance with alpha=0.35
    """
    return ColorMapper(alpha=0.35)


def validate_probability_map(prob_map: np.ndarray) -> bool:
    """
    Validate that probability map is in correct format.
    
    Args:
        prob_map: Probability map to validate
        
    Returns:
        True if valid
    """
    # Check 2D array
    if len(prob_map.shape) != 2:
        logger.error(f"Probability map must be 2D, got shape {prob_map.shape}")
        return False
    
    # Check value range
    min_val = np.min(prob_map)
    max_val = np.max(prob_map)
    
    if min_val < 0.0 or max_val > 1.0:
        logger.error(f"Probability map must be in [0, 1], got range [{min_val}, {max_val}]")
        return False
    
    return True
