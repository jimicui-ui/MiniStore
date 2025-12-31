"""
File serving API routes.
"""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from pathlib import Path
from config import settings

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/{file_type}/{filename}", status_code=status.HTTP_200_OK)
async def serve_file(
    file_type: str,
    filename: str
):
    """Serve uploaded files (products, branding assets)."""
    from urllib.parse import unquote
    
    # URL decode the file_type in case it's encoded (e.g., branding%2Flogo -> branding/logo)
    file_type = unquote(file_type)
    
    # Validate file type
    valid_types = ["products", "branding/icon", "branding/logo", "branding/background"]
    if file_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Valid types: {valid_types}"
        )
    
    # Build file path - handle nested paths like "branding/logo"
    # Split file_type by "/" and join with Path
    path_parts = file_type.split("/")
    file_path = Path(settings.upload_dir)
    for part in path_parts:
        file_path = file_path / part
    file_path = file_path / filename
    
    # Check if file exists
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return FileResponse(
        path=str(file_path),
        media_type="image/jpeg"  # Default, could be improved with proper MIME type detection
    )

