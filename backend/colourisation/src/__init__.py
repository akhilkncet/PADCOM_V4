"""
PADCOM - Medical Chest X-ray Colorization
Medical-safe colorization pipeline for chest X-rays
"""

from .pipeline import PADCOMPipeline, colorize_xray_complete
from .preprocessing import XRayPreprocessor
from .segmentation import LungSegmenter
from .detection import ProbabilityMapGenerator
from .colorization import ColorMapper, XRayColorizer
from .utils import XRayVisualizer

__version__ = '1.0.0'
__author__ = 'PADCOM Development Team'

__all__ = [
    'PADCOMPipeline',
    'colorize_xray_complete',
    'XRayPreprocessor',
    'LungSegmenter',
    'ProbabilityMapGenerator',
    'ColorMapper',
    'XRayColorizer',
    'XRayVisualizer',
]

