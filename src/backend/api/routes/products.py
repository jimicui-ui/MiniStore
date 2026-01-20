"""
Product management API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional, List

from api.dependencies import get_db, get_current_user, require_admin
from api.schemas.products import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
)
from api.schemas.product_options import ProductOptionWithValuesResponse, ProductOptionValueResponse
from domain.services.product_service import ProductService
from domain.models.product import Product, ProductOption
from utils.file_upload import validate_file, save_uploaded_file, generate_unique_filename, ALLOWED_IMAGE_TYPES, MAX_PRODUCT_IMAGE_SIZE
from domain.models.user import User

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", status_code=status.HTTP_200_OK)
async def list_products(
    store_id: int = Query(...),
    category_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    include_backofhouse: bool = Query(False, description="Include on_hand_qty and in_stock (§5.1.2)"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List products with filters."""
    service = ProductService(db)
    products, total = service.list_products(
        store_id=store_id,
        category_id=category_id,
        is_active=is_active,
        search=search,
        language=language,
        include_backofhouse=include_backofhouse,
        page=page,
        limit=limit
    )

    # Return with pagination metadata
    from api.schemas.common import PaginatedResponse, PaginationMeta

    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1
    )

    # Convert SQLAlchemy models to Pydantic schemas
    product_responses = []
    for p in products:
        product_dict = ProductResponse.model_validate(p).model_dump()
        if p.category:
            product_dict['category_name'] = p.category.name
        else:
            product_dict['category_name'] = None
        if include_backofhouse:
            inv = getattr(p, 'backofhouse_item', None)
            product_dict['on_hand_qty'] = inv.on_hand_qty if inv else None
            product_dict['in_stock'] = (inv.on_hand_qty > 0) if inv else True
        product_responses.append(product_dict)

    return PaginatedResponse(data=product_responses, pagination=pagination)


@router.get("/{product_id}", status_code=status.HTTP_200_OK)
async def get_product(
    product_id: int,
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get product details."""
    from sqlalchemy.orm import joinedload
    service = ProductService(db)
    # Load category relationship
    product = db.query(Product).options(joinedload(Product.category)).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    product_dict = ProductResponse.model_validate(product).model_dump()
    # Add category_name if category is loaded
    if product.category:
        product_dict['category_name'] = product.category.name
    else:
        product_dict['category_name'] = None
    
    return {"data": product_dict}


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new product."""
    service = ProductService(db)
    product = service.create_product(
        store_id=product_data.store_id,
        name=product_data.name,
        base_price=float(product_data.base_price),
        category_id=product_data.category_id,
        sku=product_data.sku,
        description=product_data.description,
        is_active=product_data.is_active,
        image_url=product_data.image_url
    )
    product_response = ProductResponse.model_validate(product)
    return {"data": product_response}


@router.put("/{product_id}", status_code=status.HTTP_200_OK)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update product."""
    service = ProductService(db)
    product = service.update_product(
        product_id=product_id,
        name=product_update.name,
        description=product_update.description,
        base_price=float(product_update.base_price) if product_update.base_price else None,
        category_id=product_update.category_id,
        is_active=product_update.is_active,
        image_url=product_update.image_url
    )
    product_response = ProductResponse.model_validate(product)
    return {"data": product_response}


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete/disable product."""
    service = ProductService(db)
    service.delete_product(product_id)
    return None


@router.post("/{product_id}/image", status_code=status.HTTP_200_OK)
async def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Upload product image."""
    # Validate file type
    validate_file(file, MAX_PRODUCT_IMAGE_SIZE, ALLOWED_IMAGE_TYPES)
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > MAX_PRODUCT_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {MAX_PRODUCT_IMAGE_SIZE / 1024 / 1024}MB limit"
        )
    
    # Generate unique filename
    filename = generate_unique_filename(file.filename)
    
    # Save file
    file_url = save_uploaded_file(content, filename, "products")
    
    # Update product
    service = ProductService(db)
    product = service.update_product(product_id, image_url=file_url)
    
    return {"image_url": file_url}


@router.delete("/{product_id}/image", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product_image(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete product image."""
    service = ProductService(db)
    product = service.get_product(product_id)
    
    from utils.file_upload import delete_file
    if product.image_url:
        delete_file(product.image_url)
    
    service.update_product(product_id, image_url="")
    return None


@router.get("/{product_id}/options", response_model=List[ProductOptionWithValuesResponse], status_code=status.HTTP_200_OK)
async def get_product_options(
    product_id: int,
    language: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get product options/modifiers with values for cashier/order UIs."""
    from sqlalchemy.orm import joinedload

    opts = (
        db.query(ProductOption)
        .filter(ProductOption.product_id == product_id)
        .options(joinedload(ProductOption.values))
        .order_by(ProductOption.sort_order)
        .all()
    )
    out = []
    for o in opts:
        d = ProductOptionWithValuesResponse.model_validate(o).model_dump()
        d["values"] = [ProductOptionValueResponse.model_validate(v).model_dump() for v in sorted(o.values, key=lambda x: x.sort_order) if v.is_active]
        out.append(ProductOptionWithValuesResponse(**d))
    return out


@router.post("/{product_id}/options", status_code=status.HTTP_201_CREATED)
async def create_product_option(
    product_id: int,
    option_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create product option."""
    from domain.services.product_option_service import ProductOptionService
    from api.schemas.product_options import ProductOptionCreate, ProductOptionResponse
    
    service = ProductOptionService(db)
    option = service.create_option(
        store_id=option_data.get("store_id"),
        product_id=product_id,
        name=option_data.get("name"),
        selection_type=option_data.get("selection_type"),
        is_required=option_data.get("is_required", False),
        min_select=option_data.get("min_select"),
        max_select=option_data.get("max_select"),
        sort_order=option_data.get("sort_order", 0)
    )
    option_response = ProductOptionResponse.model_validate(option)
    return {"data": option_response}

