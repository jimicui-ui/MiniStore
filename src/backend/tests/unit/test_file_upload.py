"""
Unit tests for file upload utilities.
"""
import pytest
import tempfile
import os
from pathlib import Path
from fastapi import UploadFile
from io import BytesIO
from utils.file_upload import (
    validate_file,
    generate_unique_filename,
    get_upload_path,
    save_uploaded_file,
    delete_file,
    get_file_url,
    ALLOWED_IMAGE_TYPES,
    MAX_PRODUCT_IMAGE_SIZE
)


def test_validate_file_success():
    """Test successful file validation."""
    file = UploadFile(
        filename="test.jpg",
        file=BytesIO(b"fake image content"),
        headers={"content-type": "image/jpeg"}
    )
    # Should not raise exception
    validate_file(file, MAX_PRODUCT_IMAGE_SIZE, ALLOWED_IMAGE_TYPES)


def test_validate_file_invalid_type():
    """Test file validation with invalid type."""
    file = UploadFile(
        filename="test.txt",
        file=BytesIO(b"text content"),
        headers={"content-type": "text/plain"}
    )
    with pytest.raises(Exception):  # HTTPException
        validate_file(file, MAX_PRODUCT_IMAGE_SIZE, ALLOWED_IMAGE_TYPES)


def test_generate_unique_filename():
    """Test generating unique filename."""
    filename1 = generate_unique_filename("test.jpg")
    filename2 = generate_unique_filename("test.jpg")
    
    assert filename1 != filename2
    assert filename1.endswith(".jpg")
    assert filename2.endswith(".jpg")
    
    # Test with no extension
    filename3 = generate_unique_filename("test")
    assert filename3.endswith(".jpg")


def test_get_upload_path(monkeypatch):
    """Test getting upload path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        # Test products path
        path = get_upload_path("products", "test.jpg")
        assert "products" in str(path)
        assert path.parent.exists()  # Directory should exist, file may not
        
        # Test branding paths
        path = get_upload_path("branding/icon", "icon.jpg")
        assert "branding" in str(path)
        assert "icon" in str(path)


def test_save_uploaded_file(monkeypatch):
    """Test saving uploaded file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        content = b"fake image content"
        filename = "test.jpg"
        file_type = "products"
        
        url = save_uploaded_file(content, filename, file_type)
        
        assert url.startswith("/uploads/")
        assert filename in url
        
        # Verify file was saved
        file_path = Path(tmpdir) / "products" / filename
        assert file_path.exists()
        assert file_path.read_bytes() == content


def test_delete_file(monkeypatch):
    """Test deleting file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        # Create a test file
        test_file = Path(tmpdir) / "products" / "test.jpg"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"test content")
        
        # Delete using relative path
        result = delete_file("/uploads/products/test.jpg")
        assert result is True
        assert not test_file.exists()
        
        # Try to delete non-existent file
        result = delete_file("/uploads/products/nonexistent.jpg")
        assert result is False


def test_get_file_url(monkeypatch):
    """Test getting file URL."""
    from config import settings
    # Test with relative path
    url = get_file_url("uploads/products/test.jpg")
    assert url.startswith("http://") or url.startswith("/")
    
    # Test with absolute path
    url = get_file_url("/uploads/products/test.jpg")
    assert url.startswith("http://") or url.startswith("/")
    
    # Test with HTTP URL (should return as-is)
    url = get_file_url("http://example.com/image.jpg")
    assert url.startswith("http://")
    
    # Test with HTTPS URL
    url = get_file_url("https://example.com/image.jpg")
    assert url.startswith("https://")


def test_get_upload_path_all_types(monkeypatch):
    """Test getting upload path for all file types."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        # Test all branding paths
        path = get_upload_path("branding/logo", "logo.jpg")
        assert "branding" in str(path)
        assert "logo" in str(path)
        
        path = get_upload_path("branding/background", "bg.jpg")
        assert "branding" in str(path)
        assert "background" in str(path)
        
        # Test custom file type
        path = get_upload_path("custom", "file.jpg")
        assert "custom" in str(path)


def test_save_uploaded_file_all_types(monkeypatch):
    """Test saving uploaded file for all types."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        content = b"test content"
        
        # Test different file types
        for file_type in ["products", "branding/icon", "branding/logo", "branding/background"]:
            url = save_uploaded_file(content, "test.jpg", file_type)
            assert url.startswith("/uploads/")
            assert file_type.replace("/", "_") in url or file_type in url


def test_delete_file_without_prefix(monkeypatch):
    """Test deleting file without /uploads/ prefix."""
    with tempfile.TemporaryDirectory() as tmpdir:
        monkeypatch.setenv("UPLOAD_DIR", tmpdir)
        from config import settings
        settings.upload_dir = tmpdir
        
        # Create a test file
        test_file = Path(tmpdir) / "products" / "test2.jpg"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"test content")
        
        # Delete without /uploads/ prefix
        result = delete_file("products/test2.jpg")
        assert result is True
        assert not test_file.exists()

