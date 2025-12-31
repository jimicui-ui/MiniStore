"""
File serving API routes.
"""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from pathlib import Path
from config import settings

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/{file_path:path}", status_code=status.HTTP_200_OK)
async def serve_file(
    file_path: str
):
    """Serve uploaded files (products, branding assets)."""
    from urllib.parse import unquote
    
    # URL decode the path
    file_path = unquote(file_path)
    
    # Split path into parts - last part is filename, rest is file_type
    path_parts = file_path.split("/")
    if len(path_parts) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file path format"
        )
    
    filename = path_parts[-1]
    file_type = "/".join(path_parts[:-1])
    
    # Validate file type
    valid_types = ["products", "branding/icon", "branding/logo", "branding/background"]
    if file_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Valid types: {valid_types}"
        )
    
    # Build file path - handle nested paths like "branding/logo"
    # Split file_type by "/" and join with Path
    type_parts = file_type.split("/")
    full_file_path = Path(settings.upload_dir)
    for part in type_parts:
        full_file_path = full_file_path / part
    full_file_path = full_file_path / filename
    
    # Check if file exists
    if not full_file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return FileResponse(
        path=str(full_file_path),
        media_type="image/jpeg"  # Default, could be improved with proper MIME type detection
    )

