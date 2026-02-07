"""
PADCOM - I/O Utilities
File operations and configuration loading
"""

import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def load_config(config_path: Path = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file (uses default if None)
        
    Returns:
        Configuration dictionary
    """
    if config_path is None:
        # Default config path
        config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    
    config_path = Path(config_path)
    
    if not config_path.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_default_config()
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return get_default_config()


def get_default_config() -> Dict[str, Any]:
    """Get default configuration."""
    return {
        'preprocessing': {
            'target_size': [512, 512],
            'normalize': True,
        },
        'segmentation': {
            'model_type': 'threshold',
            'confidence_threshold': 0.5,
        },
        'detection': {
            'model_type': 'intensity',
            'probability_smoothing': True,
        },
        'colorization': {
            'alpha': 0.35,
            'colorize_only_lungs': True,
        },
        'visualization': {
            'show_legend': True,
            'show_disclaimer': True,
            'output_format': 'png',
        }
    }


def save_results_metadata(output_path: Path, metadata: Dict[str, Any]):
    """
    Save processing metadata as JSON.
    
    Args:
        output_path: Output file path
        metadata: Metadata dictionary
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"Metadata saved to {output_path}")


def setup_logging(log_level: str = 'INFO', log_file: Optional[Path] = None):
    """
    Setup logging configuration.
    
    Args:
        log_level: Logging level ('DEBUG', 'INFO', 'WARNING', 'ERROR')
        log_file: Optional log file path
    """
    handlers = [logging.StreamHandler()]
    
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        handlers=handlers
    )
    
    logger.info(f"Logging initialized at {log_level} level")


def ensure_directories(config: Dict[str, Any]):
    """
    Ensure all required directories exist.
    
    Args:
        config: Configuration dictionary
    """
    paths = config.get('paths', {})
    
    for key, path_str in paths.items():
        path = Path(path_str)
        path.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Ensured directory exists: {path}")
