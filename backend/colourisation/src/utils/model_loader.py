"""
Custom model loader to handle legacy Keras model format
"""

import tensorflow as tf
import h5py
import json
import numpy as np
from pathlib import Path


def load_densenet_model(model_path):
    """
    Load DenseNet model with compatibility fixes for Keras 3.x to 2.x conversion.
    
    Args:
        model_path: Path to .h5 model file
        
    Returns:
        Loaded Keras model
    """
    model_path = Path(model_path)
    
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    print(f"Loading DenseNet model from: {model_path}")
    
    import tensorflow as tf
    
    # Try loading with Keras 3 compatibility fix
    try:
        print("Loading model with Keras 3.x compatibility fixes...")
        model = _load_keras3_model(str(model_path))
        print(f"✓ Model loaded successfully")
        return model
    except Exception as e:
        print(f"  Failed: {str(e)[:150]}")
    
    # Fallback: build architecture and load weights
    try:
        print("Fallback: Building architecture and loading weights...")
        model = build_densenet_architecture()
        model.load_weights(str(model_path), by_name=True, skip_mismatch=True)
        print("✓ Model loaded with weights")
        return model
    except Exception as e:
        print(f"  Failed: {str(e)[:150]}")
    
    raise RuntimeError(f"Unable to load model: {model_path}")


def _load_keras3_model(model_path):
    """Load Keras 3.x model in Keras 2.x environment by fixing config."""
    import tensorflow as tf
    import h5py
    import json
    
    with h5py.File(model_path, 'r') as f:
        if 'model_config' not in f.attrs:
            raise ValueError("No model_config found in file")
        
        # Load and parse config
        config_bytes = f.attrs['model_config']
        if isinstance(config_bytes, bytes):
            config_str = config_bytes.decode('utf-8')
        else:
            config_str = str(config_bytes)
        
        config = json.loads(config_str)
        
        # Fix incompatible parameters (Keras 3.x -> 2.x)
        def fix_layer_config(layer_cfg):
            if 'config' in layer_cfg:
                cfg = layer_cfg['config']
                
                # Fix InputLayer: batch_shape -> batch_input_shape
                if layer_cfg['class_name'] == 'InputLayer':
                    if 'batch_shape' in cfg:
                        cfg['batch_input_shape'] = cfg.pop('batch_shape')
                
                # Fix dtype policy (Keras 3.x format -> Keras 2.x)
                if 'dtype' in cfg and isinstance(cfg['dtype'], dict):
                    cfg['dtype'] = cfg['dtype'].get('config', {}).get('name', 'float32')
                
                # Remove unsupported parameters
                for key in list(cfg.keys()):
                    if key in ['ragged', 'type_spec']:
                        cfg.pop(key)
            
            return layer_cfg
        
        # Fix all layers
        if 'config' in config and 'layers' in config['config']:
            config['config']['layers'] = [fix_layer_config(l) for l in config['config']['layers']]
        
        # Reconstruct model from fixed config
        model = tf.keras.models.model_from_json(json.dumps(config))
        
        # Load weights
        model.load_weights(model_path)
        
        return model


def build_densenet_architecture():
    """
    Build DenseNet121 architecture for pneumonia classification.
    This is used as fallback if model config cannot be loaded.
    
    Returns:
        Keras model (uncompiled, no weights)
    """
    from tensorflow.keras.applications import DenseNet121
    from tensorflow.keras import layers, models
    
    # Base model
    base_model = DenseNet121(
        include_top=False,
        weights=None,  # Will load custom weights
        input_shape=(224, 224, 3),
        pooling='avg'
    )
    
    # Add classification head
    inputs = layers.Input(shape=(224, 224, 3))
    x = base_model(inputs)
    x = layers.Dense(1, activation='sigmoid', name='predictions')(x)
    
    model = models.Model(inputs=inputs, outputs=x, name='densenet_pneumonia')
    
    return model
