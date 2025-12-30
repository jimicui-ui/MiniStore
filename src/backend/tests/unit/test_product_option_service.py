"""
Unit tests for product option service.
"""
import pytest
from domain.services.product_option_service import ProductOptionService
from domain.models.product import ProductOption, ProductOptionValue
from domain.exceptions import ValidationError, NotFoundError


def test_create_option_success(db_session, test_store):
    """Test creating product option."""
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
    
    service = ProductOptionService(db_session)
    option = service.create_option(
        store_id=test_store.id,
        product_id=product.id,
        name="Size",
        selection_type="single",
        is_required=False
    )
    
    assert option.name == "Size"
    assert option.selection_type == "single"


def test_create_option_invalid_selection_type(db_session, test_store):
    """Test creating option with invalid selection type."""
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
    
    service = ProductOptionService(db_session)
    
    with pytest.raises(ValidationError):
        service.create_option(
            store_id=test_store.id,
            product_id=product.id,
            name="Size",
            selection_type="invalid",
            is_required=False
        )


def test_create_option_single_with_min_select_gt_1(db_session, test_store):
    """Test creating single selection option with min_select > 1."""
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
    
    service = ProductOptionService(db_session)
    
    with pytest.raises(ValidationError):
        service.create_option(
            store_id=test_store.id,
            product_id=product.id,
            name="Size",
            selection_type="single",
            is_required=False,
            min_select=2
        )


def test_update_option_success(db_session, test_store):
    """Test updating product option."""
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
    
    service = ProductOptionService(db_session)
    updated = service.update_option(
        option_id=option.id,
        name="Updated Size",
        is_required=True
    )
    
    assert updated.name == "Updated Size"
    assert updated.is_required is True


def test_update_option_invalid_selection_type(db_session, test_store):
    """Test updating option with invalid selection type."""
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
    
    service = ProductOptionService(db_session)
    
    with pytest.raises(ValidationError):
        service.update_option(
            option_id=option.id,
            selection_type="invalid"
        )


def test_delete_option_success(db_session, test_store):
    """Test deleting product option."""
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
    
    service = ProductOptionService(db_session)
    service.delete_option(option.id)
    
    result = db_session.query(ProductOption).filter(ProductOption.id == option.id).first()
    assert result is None


def test_delete_option_not_found(db_session):
    """Test deleting non-existent option."""
    service = ProductOptionService(db_session)
    
    with pytest.raises(NotFoundError):
        service.delete_option(999)


def test_create_option_value_success(db_session, test_store):
    """Test creating option value."""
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
    
    service = ProductOptionService(db_session)
    value = service.create_option_value(
        store_id=test_store.id,
        option_id=option.id,
        name="Large",
        price_delta=2.00
    )
    
    assert value.name == "Large"
    assert value.price_delta == 2.00


def test_create_option_value_option_not_found(db_session, test_store):
    """Test creating option value with non-existent option."""
    service = ProductOptionService(db_session)
    
    with pytest.raises(NotFoundError):
        service.create_option_value(
            store_id=test_store.id,
            option_id=999,
            name="Large",
            price_delta=2.00
        )


def test_update_option_value_success(db_session, test_store):
    """Test updating option value."""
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
    
    service = ProductOptionService(db_session)
    updated = service.update_option_value(
        value_id=value.id,
        name="Extra Large",
        price_delta=3.00
    )
    
    assert updated.name == "Extra Large"
    assert updated.price_delta == 3.00


def test_delete_option_value_success(db_session, test_store):
    """Test deleting option value."""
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
    
    service = ProductOptionService(db_session)
    service.delete_option_value(value.id)
    
    result = db_session.query(ProductOptionValue).filter(ProductOptionValue.id == value.id).first()
    assert result is None

