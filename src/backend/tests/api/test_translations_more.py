"""
Additional API tests for translation endpoints.
"""
import pytest
from fastapi.testclient import TestClient


def test_get_product_option_translations(client, test_store, admin_token, db_session):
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
    
    response = client.get(
        f"/api/v1/product-options/{option.id}/translations",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product_option_translation(client, test_store, admin_token, db_session):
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
    
    response = client.post(
        f"/api/v1/product-options/{option.id}/translations",
        json={"language_code": "fr", "name": "Taille"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["language_code"] == "fr"
    assert data["name"] == "Taille"


def test_get_product_option_value_translations(client, test_store, admin_token, db_session):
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
    
    response = client.get(
        f"/api/v1/product-option-values/{value.id}/translations",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product_option_value_translation(client, test_store, admin_token, db_session):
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
    
    response = client.post(
        f"/api/v1/product-option-values/{value.id}/translations",
        json={"language_code": "fr", "name": "Grand"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["language_code"] == "fr"
    assert data["name"] == "Grand"


def test_get_discount_translations(client, test_store, admin_token, db_session):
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
    
    response = client.get(
        f"/api/v1/discounts/{discount.id}/translations",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_discount_translation(client, test_store, admin_token, db_session):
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
    
    response = client.post(
        f"/api/v1/discounts/{discount.id}/translations",
        json={"language_code": "fr", "name": "Réduction Test"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["language_code"] == "fr"
    assert data["name"] == "Réduction Test"

