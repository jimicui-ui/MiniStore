"""
File upload handling utilities.
"""
import os
import uuid
from pathlib import Path
from typing import Optional
from fastapi import UploadFile, HTTPException
from config import settings


ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
MAX_PRODUCT_IMAGE_SIZE = 2 * 1024 * 1024  # 2MB
MAX_BRANDING_SIZE = 5 * 1024 * 1024  # 5MB


def validate_file(file: UploadFile, max_size: int, allowed_types: list) -> None:
    """Validate uploaded file."""
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Note: File size validation should be done after reading content
    # This is a basic check - actual size check happens in route handler


def generate_unique_filename(original_filename: str) -> str:
    """Generate a unique filename using UUID."""
    ext = original_filename.split('.')[-1] if '.' in original_filename else 'jpg'
    return f"{uuid.uuid4()}.{ext}"


def get_upload_path(file_type: str, filename: str) -> Path:
    """Get the full path for storing an uploaded file."""
    base_path = Path(settings.upload_dir)
    
    if file_type == "products":
        upload_path = base_path / "products"
    elif file_type == "branding/icon":
        upload_path = base_path / "branding" / "icon"
    elif file_type == "branding/logo":
        upload_path = base_path / "branding" / "logo"
    elif file_type == "branding/background":
        upload_path = base_path / "branding" / "background"
    else:
        upload_path = base_path / file_type
    
    upload_path.mkdir(parents=True, exist_ok=True)
    return upload_path / filename


def save_uploaded_file(content: bytes, filename: str, file_type: str) -> str:
    """Save uploaded file and return relative URL path."""
    file_path = get_upload_path(file_type, filename)
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Return relative path for storage in database
    return f"/uploads/{file_type}/{filename}"


def delete_file(file_path: str) -> bool:
    """Delete a file from the filesystem."""
    try:
        # Remove /uploads prefix if present
        if file_path.startswith("/uploads/"):
            file_path = file_path.replace("/uploads/", "")
        
        full_path = Path(settings.upload_dir) / file_path
        if full_path.exists():
            full_path.unlink()
            return True
        return False
    except Exception:
        return False


def get_file_url(file_path: str) -> str:
    """Get full URL for a file path."""
    if file_path.startswith("http"):
        return file_path
    
    if not file_path.startswith("/"):
        file_path = f"/{file_path}"
    
    return f"{settings.api_base_url}{file_path}"


