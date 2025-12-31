"""
Unit tests for translation service.
"""
import pytest
from domain.services.translation_service import TranslationService
from domain.models.product import ProductTranslation, ProductOptionTranslation, ProductOptionValueTranslation
from domain.models.category import CategoryTranslation
from domain.models.discount import DiscountTranslation
from domain.exceptions import ValidationError, NotFoundError


def test_get_product_translations(db_session, test_store):
    """Test getting product translations."""
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    translation = ProductTranslation(
        store_id=test_store.id,
        product_id=product.id,
        language_code="fr",
        name="Produit Test"
    )
    db_session.add(translation)
    db_session.commit()
    
    service = TranslationService(db_session)
    translations = service.get_product_translations(product.id)
    
    assert len(translations) == 1
    assert translations[0].language_code == "fr"


def test_create_product_translation_success(db_session, test_store):
    """Test creating product translation."""
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    service = TranslationService(db_session)
    translation = service.create_or_update_product_translation(
        product_id=product.id,
        language_code="fr",
        name="Produit Test",
        description="Description en français"
    )
    
    assert translation.language_code == "fr"
    assert translation.name == "Produit Test"
    assert translation.description == "Description en français"


def test_create_product_translation_invalid_language(db_session, test_store):
    """Test creating product translation with invalid language."""
    from domain.models.product import Product
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    service = TranslationService(db_session)
    
    with pytest.raises(ValidationError):
        service.create_or_update_product_translation(
            product_id=product.id,
            language_code="invalid",
            name="Test"
        )


def test_create_product_translation_product_not_found(db_session):
    """Test creating translation for non-existent product."""
    service = TranslationService(db_session)
    
    with pytest.raises(NotFoundError):
        service.create_or_update_product_translation(
            product_id=999,
            language_code="fr",
            name="Test"
        )


def test_get_category_translations(db_session, test_store):
    """Test getting category translations."""
    from domain.models.category import Category
    
    category = Category(store_id=test_store.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    translation = CategoryTranslation(
        store_id=test_store.id,
        category_id=category.id,
        language_code="fr",
        name="Catégorie Test"
    )
    db_session.add(translation)
    db_session.commit()
    
    service = TranslationService(db_session)
    translations = service.get_category_translations(category.id)
    
    assert len(translations) == 1
    assert translations[0].language_code == "fr"


def test_create_category_translation_success(db_session, test_store):
    """Test creating category translation."""
    from domain.models.category import Category
    
    category = Category(store_id=test_store.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    service = TranslationService(db_session)
    translation = service.create_or_update_category_translation(
        category_id=category.id,
        language_code="fr",
        name="Catégorie Test"
    )
    
    assert translation.language_code == "fr"
    assert translation.name == "Catégorie Test"


def test_get_product_option_translations(db_session, test_store):
    """Test getting product option translations."""
    from domain.models.product import Product, ProductOption
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    translation = ProductOptionTranslation(
        store_id=test_store.id,
        option_id=option.id,
        language_code="fr",
        name="Taille"
    )
    db_session.add(translation)
    db_session.commit()
    
    service = TranslationService(db_session)
    translations = service.get_product_option_translations(option.id)
    
    assert len(translations) == 1
    assert translations[0].language_code == "fr"


def test_create_product_option_translation_success(db_session, test_store):
    """Test creating product option translation."""
    from domain.models.product import Product, ProductOption
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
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
    
    assert translation.language_code == "fr"
    assert translation.name == "Taille"


def test_get_product_option_value_translations(db_session, test_store):
    """Test getting product option value translations."""
    from domain.models.product import Product, ProductOption, ProductOptionValue
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    translation = ProductOptionValueTranslation(
        store_id=test_store.id,
        value_id=value.id,
        language_code="fr",
        name="Grand"
    )
    db_session.add(translation)
    db_session.commit()
    
    service = TranslationService(db_session)
    translations = service.get_product_option_value_translations(value.id)
    
    assert len(translations) == 1
    assert translations[0].language_code == "fr"


def test_create_product_option_value_translation_success(db_session, test_store):
    """Test creating product option value translation."""
    from domain.models.product import Product, ProductOption, ProductOptionValue
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    option = ProductOption(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    db_session.add(option)
    db_session.commit()
    db_session.refresh(option)
    
    value = ProductOptionValue(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00,
        is_active=True
    )
    db_session.add(value)
    db_session.commit()
    db_session.refresh(value)
    
    service = TranslationService(db_session)
    translation = service.create_or_update_product_option_value_translation(
        value_id=value.id,
        language_code="fr",
        name="Grand"
    )
    
    assert translation.language_code == "fr"
    assert translation.name == "Grand"


def test_get_discount_translations(db_session, test_store):
    """Test getting discount translations."""
    from domain.models.discount import Discount
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percent",
        value=10.00,
        is_active=True
    )
    db_session.add(discount)
    db_session.commit()
    db_session.refresh(discount)
    
    translation = DiscountTranslation(
        store_id=test_store.id,
        discount_id=discount.id,
        language_code="fr",
        name="Réduction Test"
    )
    db_session.add(translation)
    db_session.commit()
    
    service = TranslationService(db_session)
    translations = service.get_discount_translations(discount.id)
    
    assert len(translations) == 1
    assert translations[0].language_code == "fr"


def test_create_discount_translation_success(db_session, test_store):
    """Test creating discount translation."""
    from domain.models.discount import Discount
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percent",
        value=10.00,
        is_active=True
    )
    db_session.add(discount)
    db_session.commit()
    db_session.refresh(discount)
    
    service = TranslationService(db_session)
    translation = service.create_or_update_discount_translation(
        discount_id=discount.id,
        language_code="fr",
        name="Réduction Test"
    )
    
    assert translation.language_code == "fr"
    assert translation.name == "Réduction Test"

