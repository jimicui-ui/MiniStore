"""
Product service for product catalog management.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.product import Product, ProductOption, ProductOptionValue
from domain.models.category import Category
from domain.exceptions import NotFoundError, ValidationError


class ProductService:
    """Service for product operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_product(self, product_id: int, language: Optional[str] = None) -> Product:
        """Get product by ID with optional translation."""
        product = self.db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise NotFoundError("Product", product_id)
        return product
    
    def list_products(
        self,
        store_id: int,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
        language: Optional[str] = None,
        include_backofhouse: bool = False,
        page: int = 1,
        limit: int = 20
    ) -> tuple[List[Product], int]:
        """List products with filters and pagination."""
        from sqlalchemy.orm import joinedload

        opts = [joinedload(Product.category)]
        if include_backofhouse:
            opts.append(joinedload(Product.backofhouse_item))
        query = self.db.query(Product).options(*opts).filter(Product.store_id == store_id)

        if category_id:
            query = query.filter(Product.category_id == category_id)
        if is_active is not None:
            query = query.filter(Product.is_active == is_active)
        if search:
            from sqlalchemy import or_
            query = query.filter(or_(Product.name.ilike(f"%{search}%"), Product.sku.ilike(f"%{search}%")))

        total = query.count()
        products = query.order_by(Product.name).offset((page - 1) * limit).limit(limit).all()

        return products, total
    
    def create_product(
        self,
        store_id: int,
        name: str,
        base_price: float,
        category_id: Optional[int] = None,
        sku: Optional[str] = None,
        description: Optional[str] = None,
        is_active: bool = True,
        image_url: str = ""
    ) -> Product:
        """Create a new product."""
        if base_price < 0:
            raise ValidationError("Base price cannot be negative")
        
        if category_id:
            category = self.db.query(Category).filter(
                Category.id == category_id,
                Category.store_id == store_id
            ).first()
            if not category:
                raise NotFoundError("Category", category_id)
        
        product = Product(
            store_id=store_id,
            category_id=category_id,
            sku=sku,
            name=name,
            description=description,
            base_price=base_price,
            is_active=is_active,
            image_url=image_url
        )
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product
    
    def update_product(
        self,
        product_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        base_price: Optional[float] = None,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        image_url: Optional[str] = None
    ) -> Product:
        """Update product."""
        product = self.get_product(product_id)
        
        if name is not None:
            product.name = name
        if description is not None:
            product.description = description
        if base_price is not None:
            if base_price < 0:
                raise ValidationError("Base price cannot be negative")
            product.base_price = base_price
        if category_id is not None:
            if category_id:
                category = self.db.query(Category).filter(
                    Category.id == category_id,
                    Category.store_id == product.store_id
                ).first()
                if not category:
                    raise NotFoundError("Category", category_id)
            product.category_id = category_id
        if is_active is not None:
            product.is_active = is_active
        if image_url is not None:
            product.image_url = image_url
        
        self.db.commit()
        self.db.refresh(product)
        return product
    
    def delete_product(self, product_id: int) -> None:
        """Delete/disable product."""
        product = self.get_product(product_id)
        product.is_active = False
        self.db.commit()
    
    def get_product_options(self, product_id: int) -> List[ProductOption]:
        """Get product options/modifiers."""
        product = self.get_product(product_id)
        return product.options

