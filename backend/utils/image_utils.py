"""
Image utility functions
"""

import base64
from pathlib import Path
from typing import Optional


def load_image_as_base64(image_path: str, storage_dir: Optional[Path] = None) -> Optional[str]:
    """
    Load an image from storage and return as base64 string
    
    Args:
        image_path: Relative path from storage/ (e.g. "inputs/products/product.png")
        storage_dir: Absolute path to storage directory
        
    Returns:
        Base64 encoded image string (without data URL prefix)
    """
    if not image_path:
        return None
    
    if storage_dir:
        full_path = storage_dir / image_path
    else:
        full_path = Path(image_path)
    
    if not full_path.exists():
        return None
    
    with open(full_path, 'rb') as f:
        image_bytes = f.read()
    
    return base64.b64encode(image_bytes).decode('utf-8')


def get_image_full_path(image_path: str, storage_dir: Path) -> Optional[Path]:
    """
    Get full path to an image
    
    Args:
        image_path: Relative path from storage/
        storage_dir: Absolute path to storage directory
        
    Returns:
        Full path to image file
    """
    if not image_path:
        return None
    
    return storage_dir / image_path

