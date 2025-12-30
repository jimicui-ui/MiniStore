"""
Store branding management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session

from api.dependencies import get_db, require_admin
from domain.services.store_service import StoreService
from utils.file_upload import (
    validate_file, save_uploaded_file, generate_unique_filename, delete_file,
    ALLOWED_IMAGE_TYPES, MAX_BRANDING_SIZE
)
from domain.models.user import User

router = APIRouter(prefix="/stores", tags=["stores"])


@router.post("/{store_id}/branding/icon", status_code=status.HTTP_200_OK)
async def upload_store_icon(
    store_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Upload store icon/favicon."""
    validate_file(file, MAX_BRANDING_SIZE, ALLOWED_IMAGE_TYPES)
    
    content = await file.read()
    if len(content) > MAX_BRANDING_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {MAX_BRANDING_SIZE / 1024 / 1024}MB limit"
        )
    
    filename = generate_unique_filename(file.filename)
    file_url = save_uploaded_file(content, filename, "branding/icon")
    
    service = StoreService(db)
    store = service.get_store(store_id)
    store.icon_url = file_url
    db.commit()
    
    return {"icon_url": file_url}


@router.post("/{store_id}/branding/logo", status_code=status.HTTP_200_OK)
async def upload_store_logo(
    store_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Upload store logo."""
    validate_file(file, MAX_BRANDING_SIZE, ALLOWED_IMAGE_TYPES)
    
    content = await file.read()
    if len(content) > MAX_BRANDING_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {MAX_BRANDING_SIZE / 1024 / 1024}MB limit"
        )
    
    filename = generate_unique_filename(file.filename)
    file_url = save_uploaded_file(content, filename, "branding/logo")
    
    service = StoreService(db)
    store = service.get_store(store_id)
    store.logo_url = file_url
    db.commit()
    
    return {"logo_url": file_url}


@router.post("/{store_id}/branding/background", status_code=status.HTTP_200_OK)
async def upload_store_background(
    store_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Upload background picture."""
    validate_file(file, MAX_BRANDING_SIZE, ALLOWED_IMAGE_TYPES)
    
    content = await file.read()
    if len(content) > MAX_BRANDING_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {MAX_BRANDING_SIZE / 1024 / 1024}MB limit"
        )
    
    filename = generate_unique_filename(file.filename)
    file_url = save_uploaded_file(content, filename, "branding/background")
    
    service = StoreService(db)
    store = service.get_store(store_id)
    store.background_image_url = file_url
    db.commit()
    
    return {"background_image_url": file_url}


@router.delete("/{store_id}/branding/icon", status_code=status.HTTP_204_NO_CONTENT)
async def delete_store_icon(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete store icon."""
    service = StoreService(db)
    store = service.get_store(store_id)
    
    if store.icon_url:
        delete_file(store.icon_url)
    
    store.icon_url = None
    db.commit()
    return None


@router.delete("/{store_id}/branding/logo", status_code=status.HTTP_204_NO_CONTENT)
async def delete_store_logo(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete store logo."""
    service = StoreService(db)
    store = service.get_store(store_id)
    
    if store.logo_url:
        delete_file(store.logo_url)
    
    store.logo_url = None
    db.commit()
    return None


@router.delete("/{store_id}/branding/background", status_code=status.HTTP_204_NO_CONTENT)
async def delete_store_background(
    store_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete background picture."""
    service = StoreService(db)
    store = service.get_store(store_id)
    
    if store.background_image_url:
        delete_file(store.background_image_url)
    
    store.background_image_url = None
    db.commit()
    return None

