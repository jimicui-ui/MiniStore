"""
Translation service for managing multi-language translations.
"""
from typing import Optional, List
from sqlalchemy.orm import Session

from domain.models.product import ProductTranslation, ProductOptionTranslation, ProductOptionValueTranslation
from domain.models.category import CategoryTranslation
from domain.models.discount import DiscountTranslation
from domain.exceptions import NotFoundError, ValidationError


class TranslationService:
    """Service for translation operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    # Product Translations
    def get_product_translations(self, product_id: int) -> List[ProductTranslation]:
        """Get all translations for a product."""
        return self.db.query(ProductTranslation).filter(
            ProductTranslation.product_id == product_id
        ).all()
    
    def create_or_update_product_translation(
        self,
        product_id: int,
        language_code: str,
        name: str,
        description: Optional[str] = None
    ) -> ProductTranslation:
        """Create or update product translation."""
        from domain.models.product import Product
        
        if language_code not in ["en", "fr", "zh"]:
            raise ValidationError("Invalid language code. Must be en, fr, or zh")
        
        # Get product to get store_id
        product = self.db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise NotFoundError("Product", product_id)
        
        translation = self.db.query(ProductTranslation).filter(
            ProductTranslation.product_id == product_id,
            ProductTranslation.language_code == language_code
        ).first()
        
        if translation:
            translation.name = name
            if description is not None:
                translation.description = description
        else:
            translation = ProductTranslation(
                store_id=product.store_id,
                product_id=product_id,
                language_code=language_code,
                name=name,
                description=description
            )
            self.db.add(translation)
        
        self.db.commit()
        self.db.refresh(translation)
        return translation
    
    def delete_product_translation(self, product_id: int, language_code: str) -> None:
        """Delete product translation."""
        translation = self.db.query(ProductTranslation).filter(
            ProductTranslation.product_id == product_id,
            ProductTranslation.language_code == language_code
        ).first()
        
        if translation:
            self.db.delete(translation)
            self.db.commit()
    
    # Category Translations
    def get_category_translations(self, category_id: int) -> List[CategoryTranslation]:
        """Get all translations for a category."""
        return self.db.query(CategoryTranslation).filter(
            CategoryTranslation.category_id == category_id
        ).all()
    
    def create_or_update_category_translation(
        self,
        category_id: int,
        language_code: str,
        name: str
    ) -> CategoryTranslation:
        """Create or update category translation."""
        if language_code not in ["en", "fr", "zh"]:
            raise ValidationError("Invalid language code. Must be en, fr, or zh")
        
        translation = self.db.query(CategoryTranslation).filter(
            CategoryTranslation.category_id == category_id,
            CategoryTranslation.language_code == language_code
        ).first()
        
        if translation:
            translation.name = name
        else:
            # Get category to get store_id
            from domain.models.category import Category
            category = self.db.query(Category).filter(Category.id == category_id).first()
            if not category:
                raise NotFoundError("Category", category_id)
            translation = CategoryTranslation(
                store_id=category.store_id,
                category_id=category_id,
                language_code=language_code,
                name=name
            )
            self.db.add(translation)
        
        self.db.commit()
        self.db.refresh(translation)
        return translation
    
    def delete_category_translation(self, category_id: int, language_code: str) -> None:
        """Delete category translation."""
        translation = self.db.query(CategoryTranslation).filter(
            CategoryTranslation.category_id == category_id,
            CategoryTranslation.language_code == language_code
        ).first()
        
        if translation:
            self.db.delete(translation)
            self.db.commit()
    
    # Product Option Translations
    def get_product_option_translations(self, option_id: int) -> List[ProductOptionTranslation]:
        """Get all translations for a product option."""
        return self.db.query(ProductOptionTranslation).filter(
            ProductOptionTranslation.option_id == option_id
        ).all()
    
    def create_or_update_product_option_translation(
        self,
        option_id: int,
        language_code: str,
        name: str
    ) -> ProductOptionTranslation:
        """Create or update product option translation."""
        from domain.models.product import ProductOption
        from domain.exceptions import ValidationError, NotFoundError
        
        if language_code not in ["en", "fr", "zh"]:
            raise ValidationError("Invalid language code. Must be en, fr, or zh")
        
        # Get option to retrieve store_id
        option = self.db.query(ProductOption).filter(ProductOption.id == option_id).first()
        if not option:
            raise NotFoundError("ProductOption", option_id)
        
        translation = self.db.query(ProductOptionTranslation).filter(
            ProductOptionTranslation.option_id == option_id,
            ProductOptionTranslation.language_code == language_code
        ).first()
        
        if translation:
            translation.name = name
        else:
            translation = ProductOptionTranslation(
                store_id=option.store_id,
                option_id=option_id,
                language_code=language_code,
                name=name
            )
            self.db.add(translation)
        
        self.db.commit()
        self.db.refresh(translation)
        return translation
    
    # Product Option Value Translations
    def get_product_option_value_translations(self, value_id: int) -> List[ProductOptionValueTranslation]:
        """Get all translations for a product option value."""
        return self.db.query(ProductOptionValueTranslation).filter(
            ProductOptionValueTranslation.value_id == value_id
        ).all()
    
    def create_or_update_product_option_value_translation(
        self,
        value_id: int,
        language_code: str,
        name: str
    ) -> ProductOptionValueTranslation:
        """Create or update product option value translation."""
        from domain.models.product import ProductOptionValue
        from domain.exceptions import ValidationError, NotFoundError
        
        if language_code not in ["en", "fr", "zh"]:
            raise ValidationError("Invalid language code. Must be en, fr, or zh")
        
        # Get value to retrieve store_id
        value = self.db.query(ProductOptionValue).filter(ProductOptionValue.id == value_id).first()
        if not value:
            raise NotFoundError("ProductOptionValue", value_id)
        
        translation = self.db.query(ProductOptionValueTranslation).filter(
            ProductOptionValueTranslation.value_id == value_id,
            ProductOptionValueTranslation.language_code == language_code
        ).first()
        
        if translation:
            translation.name = name
        else:
            translation = ProductOptionValueTranslation(
                store_id=value.store_id,
                value_id=value_id,
                language_code=language_code,
                name=name
            )
            self.db.add(translation)
        
        self.db.commit()
        self.db.refresh(translation)
        return translation
    
    # Discount Translations
    def get_discount_translations(self, discount_id: int) -> List[DiscountTranslation]:
        """Get all translations for a discount."""
        return self.db.query(DiscountTranslation).filter(
            DiscountTranslation.discount_id == discount_id
        ).all()
    
    def create_or_update_discount_translation(
        self,
        discount_id: int,
        language_code: str,
        name: str
    ) -> DiscountTranslation:
        """Create or update discount translation."""
        if language_code not in ["en", "fr", "zh"]:
            raise ValidationError("Invalid language code. Must be en, fr, or zh")
        
        translation = self.db.query(DiscountTranslation).filter(
            DiscountTranslation.discount_id == discount_id,
            DiscountTranslation.language_code == language_code
        ).first()
        
        if translation:
            translation.name = name
        else:
            # Get discount to get store_id
            from domain.models.discount import Discount
            discount = self.db.query(Discount).filter(Discount.id == discount_id).first()
            if not discount:
                raise NotFoundError("Discount", discount_id)
            translation = DiscountTranslation(
                store_id=discount.store_id,
                discount_id=discount_id,
                language_code=language_code,
                name=name
            )
            self.db.add(translation)
        
        self.db.commit()
        self.db.refresh(translation)
        return translation

