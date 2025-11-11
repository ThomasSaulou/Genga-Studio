"""
Tests for image utility functions
"""
import pytest
import base64
from pathlib import Path
from utils.image_utils import load_image_as_base64, get_image_full_path


class TestLoadImageAsBase64:
    """Tests for load_image_as_base64 function"""
    
    def test_load_image_success(self, temp_storage_dir, create_test_image):
        """Test successfully loading an image as base64"""
        # Create a test image
        image_content = b"fake_image_data"
        image_path = create_test_image("inputs/products/test.png", image_content)
        
        # Load as base64
        result = load_image_as_base64("inputs/products/test.png", temp_storage_dir)
        
        assert result is not None
        assert isinstance(result, str)
        
        # Verify it's valid base64
        decoded = base64.b64decode(result)
        assert decoded == image_content
    
    def test_load_image_not_found(self, temp_storage_dir):
        """Test loading non-existent image"""
        result = load_image_as_base64("inputs/products/nonexistent.png", temp_storage_dir)
        assert result is None
    
    def test_load_image_none_path(self, temp_storage_dir):
        """Test loading with None path"""
        result = load_image_as_base64(None, temp_storage_dir)
        assert result is None
    
    def test_load_image_empty_path(self, temp_storage_dir):
        """Test loading with empty path"""
        result = load_image_as_base64("", temp_storage_dir)
        assert result is None
    
    def test_load_image_without_storage_dir(self, create_test_image, temp_storage_dir):
        """Test loading image with absolute path (no storage_dir)"""
        image_content = b"test_data"
        image_path = create_test_image("inputs/products/test.png", image_content)
        
        result = load_image_as_base64(str(image_path), storage_dir=None)
        
        assert result is not None
        decoded = base64.b64decode(result)
        assert decoded == image_content
    
    def test_load_different_image_formats(self, temp_storage_dir, create_test_image):
        """Test loading different image format files"""
        formats = ["test.png", "test.jpg", "test.jpeg", "test.webp"]
        
        for format_file in formats:
            image_content = f"fake_{format_file}_data".encode()
            create_test_image(f"inputs/products/{format_file}", image_content)
            
            result = load_image_as_base64(f"inputs/products/{format_file}", temp_storage_dir)
            
            assert result is not None
            decoded = base64.b64decode(result)
            assert decoded == image_content


class TestGetImageFullPath:
    """Tests for get_image_full_path function"""
    
    def test_get_full_path_success(self, temp_storage_dir):
        """Test getting full path to image"""
        relative_path = "inputs/products/test.png"
        result = get_image_full_path(relative_path, temp_storage_dir)
        
        assert result is not None
        assert isinstance(result, Path)
        assert str(result) == str(temp_storage_dir / relative_path)
    
    def test_get_full_path_none(self, temp_storage_dir):
        """Test getting full path with None"""
        result = get_image_full_path(None, temp_storage_dir)
        assert result is None
    
    def test_get_full_path_empty(self, temp_storage_dir):
        """Test getting full path with empty string"""
        result = get_image_full_path("", temp_storage_dir)
        assert result is None
    
    def test_get_full_path_nested(self, temp_storage_dir):
        """Test getting full path for nested directories"""
        relative_path = "outputs/campaign-123/heroes/product_a.png"
        result = get_image_full_path(relative_path, temp_storage_dir)
        
        assert result is not None
        assert str(result) == str(temp_storage_dir / relative_path)
    
    def test_get_full_path_with_special_chars(self, temp_storage_dir):
        """Test getting full path with special characters in filename"""
        relative_path = "inputs/products/product_name_with-special.chars_123.png"
        result = get_image_full_path(relative_path, temp_storage_dir)
        
        assert result is not None
        assert str(result) == str(temp_storage_dir / relative_path)


class TestImageUtilsIntegration:
    """Integration tests for image utilities"""
    
    def test_create_and_load_image(self, temp_storage_dir, create_test_image):
        """Test creating an image and loading it as base64"""
        # Create image
        image_content = b"integration_test_data"
        relative_path = "inputs/products/integration_test.png"
        create_test_image(relative_path, image_content)
        
        # Get full path
        full_path = get_image_full_path(relative_path, temp_storage_dir)
        assert full_path.exists()
        
        # Load as base64
        base64_data = load_image_as_base64(relative_path, temp_storage_dir)
        assert base64_data is not None
        
        # Verify content
        decoded = base64.b64decode(base64_data)
        assert decoded == image_content
    
    def test_multiple_images_in_directory(self, temp_storage_dir, create_test_image):
        """Test working with multiple images in same directory"""
        images = {
            "product_a.png": b"data_a",
            "product_b.png": b"data_b",
            "product_c.png": b"data_c"
        }
        
        for filename, content in images.items():
            relative_path = f"inputs/products/{filename}"
            create_test_image(relative_path, content)
            
            # Verify each can be loaded
            base64_data = load_image_as_base64(relative_path, temp_storage_dir)
            assert base64_data is not None
            decoded = base64.b64decode(base64_data)
            assert decoded == content

