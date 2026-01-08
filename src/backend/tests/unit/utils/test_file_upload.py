"""
Unit tests for file upload utilities.
"""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch
from utils.file_upload import (
    validate_file,
    generate_unique_filename,
    get_upload_path,
    save_uploaded_file,
    delete_file,
    get_file_url
)
from fastapi import HTTPException


@pytest.mark.unit
class TestFileValidation:
    """Test file validation."""
    
    def test_validate_file_valid_jpeg(self):
        """Test validation of valid JPEG file."""
        file = Mock()
        file.content_type = "image/jpeg"
        
        # Should not raise
        validate_file(file, 1024 * 1024, ["image/jpeg", "image/png"])
    
    def test_validate_file_valid_png(self):
        """Test validation of valid PNG file."""
        file = Mock()
        file.content_type = "image/png"
        
        validate_file(file, 1024 * 1024, ["image/jpeg", "image/png"])
    
    def test_validate_file_valid_webp(self):
        """Test validation of valid WebP file."""
        file = Mock()
        file.content_type = "image/webp"
        
        validate_file(file, 1024 * 1024, ["image/jpeg", "image/png", "image/webp"])
    
    def test_validate_file_invalid_type(self):
        """Test validation fails for invalid file type."""
        file = Mock()
        file.content_type = "application/pdf"
        
        with pytest.raises(HTTPException) as exc_info:
            validate_file(file, 1024 * 1024, ["image/jpeg", "image/png"])
        
        assert exc_info.value.status_code == 400
        assert "not allowed" in str(exc_info.value.detail).lower()


@pytest.mark.unit
class TestFilenameGeneration:
    """Test filename generation."""
    
    def test_generate_unique_filename_with_extension(self):
        """Test generating unique filename with extension."""
        filename = generate_unique_filename("test.jpg")
        
        assert filename.endswith(".jpg")
        assert len(filename) > 4  # UUID + extension
    
    def test_generate_unique_filename_no_extension(self):
        """Test generating unique filename without extension."""
        filename = generate_unique_filename("test")
        
        assert filename.endswith(".jpg")  # Default extension
        assert len(filename) > 4
    
    def test_generate_unique_filename_different_calls(self):
        """Test that different calls generate different filenames."""
        filename1 = generate_unique_filename("test.jpg")
        filename2 = generate_unique_filename("test.jpg")
        
        assert filename1 != filename2


@pytest.mark.unit
class TestUploadPath:
    """Test upload path generation."""
    
    @patch('utils.file_upload.settings')
    def test_get_upload_path_products(self, mock_settings, tmp_path):
        """Test getting upload path for products."""
        mock_settings.upload_dir = str(tmp_path)
        
        path = get_upload_path("products", "test.jpg")
        
        assert "products" in str(path)
        assert path.name == "test.jpg"
        assert path.parent.exists()
    
    @patch('utils.file_upload.settings')
    def test_get_upload_path_branding_icon(self, mock_settings, tmp_path):
        """Test getting upload path for branding icon."""
        mock_settings.upload_dir = str(tmp_path)
        
        path = get_upload_path("branding/icon", "icon.png")
        
        assert "branding" in str(path)
        assert "icon" in str(path)
        assert path.name == "icon.png"
    
    @patch('utils.file_upload.settings')
    def test_get_upload_path_branding_logo(self, mock_settings, tmp_path):
        """Test getting upload path for branding logo."""
        mock_settings.upload_dir = str(tmp_path)
        
        path = get_upload_path("branding/logo", "logo.png")
        
        assert "branding" in str(path)
        assert "logo" in str(path)
        assert path.name == "logo.png"
    
    @patch('utils.file_upload.settings')
    def test_get_upload_path_branding_background(self, mock_settings, tmp_path):
        """Test getting upload path for branding background (line 46)."""
        mock_settings.upload_dir = str(tmp_path)
        
        path = get_upload_path("branding/background", "background.jpg")
        
        assert "branding" in str(path)
        assert "background" in str(path)
        assert path.name == "background.jpg"


@pytest.mark.unit
class TestFileOperations:
    """Test file save and delete operations."""
    
    @patch('utils.file_upload.settings')
    def test_save_uploaded_file(self, mock_settings, tmp_path):
        """Test saving uploaded file."""
        mock_settings.upload_dir = str(tmp_path)
        
        content = b"test file content"
        filename = "test.jpg"
        file_type = "products"
        
        result = save_uploaded_file(content, filename, file_type)
        
        assert result.startswith("/uploads/")
        assert filename in result
        
        # Verify file was saved
        file_path = get_upload_path(file_type, filename)
        assert file_path.exists()
        assert file_path.read_bytes() == content
    
    @patch('utils.file_upload.settings')
    def test_delete_file_exists(self, mock_settings, tmp_path):
        """Test deleting existing file."""
        mock_settings.upload_dir = str(tmp_path)
        
        # Create a test file in the proper upload directory structure
        products_dir = tmp_path / "products"
        products_dir.mkdir(parents=True, exist_ok=True)
        test_file = products_dir / "test.jpg"
        test_file.write_bytes(b"test content")
        
        result = delete_file("/uploads/products/test.jpg")
        
        assert result is True
        assert not test_file.exists()
    
    @patch('utils.file_upload.settings')
    def test_delete_file_not_exists(self, mock_settings, tmp_path):
        """Test deleting non-existent file."""
        mock_settings.upload_dir = str(tmp_path)
        
        result = delete_file("/uploads/products/nonexistent.jpg")
        
        assert result is False
    
    @patch('utils.file_upload.settings')
    def test_get_file_url_relative_path(self, mock_settings):
        """Test getting file URL from relative path."""
        mock_settings.api_base_url = "http://localhost:8000"
        
        result = get_file_url("/uploads/products/test.jpg")
        
        assert result == "http://localhost:8000/uploads/products/test.jpg"
    
    @patch('utils.file_upload.settings')
    def test_get_file_url_absolute_url(self, mock_settings):
        """Test getting file URL when already absolute."""
        mock_settings.api_base_url = "http://localhost:8000"
        
        result = get_file_url("http://example.com/image.jpg")
        
        assert result == "http://example.com/image.jpg"
    
    @patch('utils.file_upload.settings')
    def test_get_file_url_no_leading_slash(self, mock_settings):
        """Test getting file URL without leading slash."""
        mock_settings.api_base_url = "http://localhost:8000"
        
        result = get_file_url("uploads/products/test.jpg")
        
        assert result == "http://localhost:8000/uploads/products/test.jpg"
    
    @patch('utils.file_upload.settings')
    def test_get_upload_path_other_file_type(self, mock_settings, tmp_path):
        """Test get_upload_path with other file_type (line 48 else branch)."""
        mock_settings.upload_dir = str(tmp_path)
        
        path = get_upload_path("other_type", "file.txt")
        
        assert "other_type" in str(path)
        assert path.name == "file.txt"
    
    @patch('utils.file_upload.settings')
    def test_delete_file_exception_handling(self, mock_settings, tmp_path):
        """Test delete_file exception handling (lines 77-78)."""
        mock_settings.upload_dir = str(tmp_path)
        
        # Test with invalid path that causes exception
        # Use a path that would cause permission error or other exception
        result = delete_file("/invalid/path/that/does/not/exist/file.txt")
        
        # Should return False on exception
        assert result is False
    
    @patch('utils.file_upload.settings')
    def test_delete_file_exception_during_unlink(self, mock_settings, tmp_path, monkeypatch):
        """Test delete_file exception during file unlink (lines 77-78)."""
        mock_settings.upload_dir = str(tmp_path)
        
        # Create a file
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")
        
        # Mock Path.unlink to raise exception
        original_unlink = Path.unlink
        def mock_unlink(self):
            raise PermissionError("Cannot delete file")
        
        monkeypatch.setattr(Path, "unlink", mock_unlink)
        
        result = delete_file("test.txt")
        
        # Should return False on exception
        assert result is False
        
        # Restore original
        monkeypatch.setattr(Path, "unlink", original_unlink)
