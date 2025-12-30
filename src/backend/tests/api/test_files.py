"""
API tests for file serving endpoints.
"""
import pytest
from fastapi.testclient import TestClient
import tempfile
from pathlib import Path


def test_serve_file_success(client, monkeypatch):
    """Test serving a file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test file
        test_file = Path(tmpdir) / "products" / "test.jpg"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"fake image content")
        
        # Mock upload_dir
        from config import settings
        original_upload_dir = settings.upload_dir
        settings.upload_dir = tmpdir
        
        try:
            response = client.get("/api/v1/files/products/test.jpg")
            assert response.status_code == 200
            assert response.content == b"fake image content"
        finally:
            settings.upload_dir = original_upload_dir


def test_serve_file_not_found(client, monkeypatch):
    """Test serving non-existent file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        from config import settings
        original_upload_dir = settings.upload_dir
        settings.upload_dir = tmpdir
        
        try:
            response = client.get("/api/v1/files/products/nonexistent.jpg")
            assert response.status_code == 404
        finally:
            settings.upload_dir = original_upload_dir


def test_serve_file_branding(client, monkeypatch):
    """Test serving branding file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # The route uses "branding/logo" as the file_type parameter
        # So the path structure is: upload_dir / "branding/logo" / filename
        # This means we need to create: tmpdir / "branding" / "logo" / "logo.jpg"
        test_file = Path(tmpdir) / "branding" / "logo" / "logo.jpg"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_bytes(b"logo content")
        
        from config import settings
        original_upload_dir = settings.upload_dir
        settings.upload_dir = tmpdir
        
        try:
            # The route pattern is /files/{file_type}/{filename}
            # where file_type is "branding/logo" (URL encoded as "branding%2Flogo")
            response = client.get("/api/v1/files/branding%2Flogo/logo.jpg")
            assert response.status_code == 200
            assert response.content == b"logo content"
        finally:
            settings.upload_dir = original_upload_dir


def test_serve_file_invalid_type(client):
    """Test serving file with invalid type."""
    response = client.get("/api/v1/files/invalid/test.jpg")
    assert response.status_code == 400

