"""
Unit tests for translation service.
"""
import pytest
from domain.services.translation_service import TranslationService
from domain.exceptions import NotFoundError, ValidationError
from tests.fixtures.database import test_store, test_product, test_category


@pytest.mark.unit
class TestTranslationService:
    """Test translation service."""
    
    def test_get_product_translations(self, db_session, test_product):
        """Test getting product translations."""
        service = TranslationService(db_session)
        
        translations = service.get_product_translations(test_product.id)
        
        assert isinstance(translations, list)
    
    def test_create_product_translation(self, db_session, test_product):
        """Test creating product translation."""
        service = TranslationService(db_session)
        
        translation = service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="fr",
            name="Produit Test",
            description="Description en français"
        )
        
        assert translation.id is not None
        assert translation.language_code == "fr"
        assert translation.name == "Produit Test"
    
    def test_create_product_translation_invalid_language(self, db_session, test_product):
        """Test creating translation with invalid language code."""
        service = TranslationService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            service.create_or_update_product_translation(
                product_id=test_product.id,
                language_code="invalid",
                name="Test"
            )
        
        assert "invalid language code" in str(exc_info.value).lower()
    
    def test_update_product_translation(self, db_session, test_product):
        """Test updating existing product translation."""
        service = TranslationService(db_session)
        
        # Create translation
        translation = service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="fr",
            name="Original"
        )
        
        # Update translation
        updated = service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="fr",
            name="Updated"
        )
        
        assert updated.id == translation.id
        assert updated.name == "Updated"
    
    def test_update_product_translation_description(self, db_session, test_product):
        """Test updating product translation description when translation exists."""
        service = TranslationService(db_session)
        
        # Create translation without description
        translation = service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="en",
            name="Test Product"
        )
        
        # Update with description (line 52: if description is not None)
        updated = service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="en",
            name="Test Product",
            description="Updated description"
        )
        
        assert updated.id == translation.id
        assert updated.description == "Updated description"
    
    def test_delete_product_translation(self, db_session, test_product):
        """Test deleting product translation."""
        service = TranslationService(db_session)
        
        service.create_or_update_product_translation(
            product_id=test_product.id,
            language_code="fr",
            name="To Delete"
        )
        
        service.delete_product_translation(test_product.id, "fr")
        
        translations = service.get_product_translations(test_product.id)
        assert not any(t.language_code == "fr" for t in translations)
    
    def test_get_category_translations(self, db_session, test_category):
        """Test getting category translations."""
        service = TranslationService(db_session)
        
        translations = service.get_category_translations(test_category.id)
        
        assert isinstance(translations, list)
    
    def test_create_category_translation(self, db_session, test_category):
        """Test creating category translation."""
        service = TranslationService(db_session)
        
        translation = service.create_or_update_category_translation(
            category_id=test_category.id,
            language_code="fr",
            name="Catégorie Test"
        )
        
        assert translation.id is not None
        assert translation.language_code == "fr"
    
    def test_update_category_translation(self, db_session, test_category):
        """Test updating existing category translation."""
        service = TranslationService(db_session)
        
        # Create translation
        translation = service.create_or_update_category_translation(
            category_id=test_category.id,
            language_code="zh",
            name="Original Category"
        )
        
        # Update translation
        updated = service.create_or_update_category_translation(
            category_id=test_category.id,
            language_code="zh",
            name="Updated Category"
        )
        
        assert updated.id == translation.id
        assert updated.name == "Updated Category"
    
    def test_delete_category_translation(self, db_session, test_category):
        """Test deleting category translation."""
        service = TranslationService(db_session)
        
        service.create_or_update_category_translation(
            category_id=test_category.id,
            language_code="zh",
            name="To Delete"
        )
        
        service.delete_category_translation(test_category.id, "zh")
        
        translations = service.get_category_translations(test_category.id)
        assert not any(t.language_code == "zh" for t in translations)
    
    def test_create_product_translation_product_not_found(self, db_session):
        """Test creating product translation with non-existent product."""
        service = TranslationService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_or_update_product_translation(
                product_id=99999,
                language_code="fr",
                name="Test"
            )
    
    def test_create_category_translation_category_not_found(self, db_session):
        """Test creating category translation with non-existent category."""
        service = TranslationService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_or_update_category_translation(
                category_id=99999,
                language_code="fr",
                name="Test"
            )
    
    def test_get_product_option_translations(self, db_session, test_store, test_product):
        """Test getting product option translations."""
        from domain.models.product import ProductOption
        
        # Create a product option
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        service = TranslationService(db_session)
        translations = service.get_product_option_translations(option.id)
        
        assert isinstance(translations, list)
    
    def test_create_product_option_translation(self, db_session, test_store, test_product):
        """Test creating product option translation."""
        from domain.models.product import ProductOption
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        service = TranslationService(db_session)
        translation = service.create_or_update_product_option_translation(
            option_id=option.id,
            language_code="fr",
            name="Taille"
        )
        
        assert translation.id is not None
        assert translation.language_code == "fr"
        assert translation.name == "Taille"
    
    def test_update_product_option_translation(self, db_session, test_store, test_product):
        """Test updating existing product option translation."""
        from domain.models.product import ProductOption
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        service = TranslationService(db_session)
        
        # Create translation
        translation = service.create_or_update_product_option_translation(
            option_id=option.id,
            language_code="fr",
            name="Taille Originale"
        )
        
        # Update translation
        updated = service.create_or_update_product_option_translation(
            option_id=option.id,
            language_code="fr",
            name="Taille Mise a Jour"
        )
        
        assert updated.id == translation.id
        assert updated.name == "Taille Mise a Jour"
    
    def test_create_product_option_translation_option_not_found(self, db_session):
        """Test creating product option translation with non-existent option."""
        service = TranslationService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_or_update_product_option_translation(
                option_id=99999,
                language_code="fr",
                name="Test"
            )
    
    def test_get_product_option_value_translations(self, db_session, test_store, test_product):
        """Test getting product option value translations."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        # Create option and value
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        service = TranslationService(db_session)
        translations = service.get_product_option_value_translations(value.id)
        
        assert isinstance(translations, list)
    
    def test_create_product_option_value_translation(self, db_session, test_store, test_product):
        """Test creating product option value translation."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        service = TranslationService(db_session)
        translation = service.create_or_update_product_option_value_translation(
            value_id=value.id,
            language_code="zh",
            name="Large Size"
        )
        
        assert translation.id is not None
        assert translation.language_code == "zh"
        assert translation.name == "Large Size"
    
    def test_update_product_option_value_translation(self, db_session, test_store, test_product):
        """Test updating existing product option value translation."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        service = TranslationService(db_session)
        
        # Create translation
        translation = service.create_or_update_product_option_value_translation(
            value_id=value.id,
            language_code="fr",
            name="Grande Taille"
        )
        
        # Update translation
        updated = service.create_or_update_product_option_value_translation(
            value_id=value.id,
            language_code="fr",
            name="Taille Grande"
        )
        
        assert updated.id == translation.id
        assert updated.name == "Taille Grande"
    
    def test_create_product_option_value_translation_value_not_found(self, db_session):
        """Test creating product option value translation with non-existent value."""
        service = TranslationService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_or_update_product_option_value_translation(
                value_id=99999,
                language_code="fr",
                name="Test"
            )
    
    def test_get_discount_translations(self, db_session, test_store):
        """Test getting discount translations."""
        from domain.models.discount import Discount
        from datetime import datetime, timedelta, timezone
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=10.0,
            is_active=True,
            start_at=datetime.now(timezone.utc) - timedelta(days=1),
            end_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        service = TranslationService(db_session)
        translations = service.get_discount_translations(discount.id)
        
        assert isinstance(translations, list)
    
    def test_create_discount_translation(self, db_session, test_store):
        """Test creating discount translation."""
        from domain.models.discount import Discount
        from datetime import datetime, timedelta, timezone
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=10.0,
            is_active=True,
            start_at=datetime.now(timezone.utc) - timedelta(days=1),
            end_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        service = TranslationService(db_session)
        translation = service.create_or_update_discount_translation(
            discount_id=discount.id,
            language_code="fr",
            name="Remise Test"
        )
        
        assert translation.id is not None
        assert translation.language_code == "fr"
        assert translation.name == "Remise Test"
    
    def test_update_discount_translation(self, db_session, test_store):
        """Test updating existing discount translation."""
        from domain.models.discount import Discount
        from datetime import datetime, timedelta, timezone
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=10.0,
            is_active=True,
            start_at=datetime.now(timezone.utc) - timedelta(days=1),
            end_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        service = TranslationService(db_session)
        
        # Create translation
        translation = service.create_or_update_discount_translation(
            discount_id=discount.id,
            language_code="zh",
            name="Discount"
        )
        
        # Update translation
        updated = service.create_or_update_discount_translation(
            discount_id=discount.id,
            language_code="zh",
            name="Updated Discount"
        )
        
        assert updated.id == translation.id
        assert updated.name == "Updated Discount"
    
    def test_create_discount_translation_discount_not_found(self, db_session):
        """Test creating discount translation with non-existent discount."""
        service = TranslationService(db_session)
        
        with pytest.raises(NotFoundError):
            service.create_or_update_discount_translation(
                discount_id=99999,
                language_code="fr",
                name="Test"
            )
    
    def test_create_category_translation_invalid_language(self, db_session, test_category):
        """Test creating category translation with invalid language code."""
        service = TranslationService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_or_update_category_translation(
                category_id=test_category.id,
                language_code="invalid",
                name="Test"
            )
    
    def test_create_product_option_translation_invalid_language(self, db_session, test_store, test_product):
        """Test creating product option translation with invalid language code."""
        from domain.models.product import ProductOption
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        service = TranslationService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_or_update_product_option_translation(
                option_id=option.id,
                language_code="invalid",
                name="Test"
            )
    
    def test_create_product_option_value_translation_invalid_language(self, db_session, test_store, test_product):
        """Test creating product option value translation with invalid language code."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        service = TranslationService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_or_update_product_option_value_translation(
                value_id=value.id,
                language_code="invalid",
                name="Test"
            )
    
    def test_create_discount_translation_invalid_language(self, db_session, test_store):
        """Test creating discount translation with invalid language code."""
        from domain.models.discount import Discount
        from datetime import datetime, timedelta, timezone
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=10.0,
            is_active=True,
            start_at=datetime.now(timezone.utc) - timedelta(days=1),
            end_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        service = TranslationService(db_session)
        
        with pytest.raises(ValidationError):
            service.create_or_update_discount_translation(
                discount_id=discount.id,
                language_code="invalid",
                name="Test"
            )
