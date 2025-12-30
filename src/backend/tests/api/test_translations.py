"""
API tests for translation endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from domain.models.store import Store
from domain.models.product import Product
from domain.models.category import Category


def test_get_product_translations(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting product translations."""
    # Create product
    product = Product(store_id=test_store.id, name="Test Product", base_price=10.00, image_url="test.jpg")
    db_session.add(product)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/products/{product.id}/translations",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product_translation(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test creating product translation."""
    product = Product(store_id=test_store.id, name="Test Product", base_price=10.00, image_url="test.jpg")
    db_session.add(product)
    db_session.commit()
    
    response = client.post(
        f"/api/v1/products/{product.id}/translations",
        json={"language_code": "fr", "name": "Produit Test", "description": "Description en français"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["language_code"] == "fr"
    assert data["name"] == "Produit Test"


def test_get_category_translations(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting category translations."""
    category = Category(store_id=test_store.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    
    response = client.get(
        f"/api/v1/categories/{category.id}/translations",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_store_languages(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test getting store languages."""
    # Update store with languages
    test_store.default_language = "en"
    test_store.supported_languages = "en,fr,zh"
    db_session.commit()
    
    response = client.get(
        f"/api/v1/stores/{test_store.id}/languages",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["default_language"] == "en"
    assert data["supported_languages"] == "en,fr,zh"


def test_delete_product_translation(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test deleting product translation."""
    product = Product(store_id=test_store.id, name="Test Product", base_price=10.00, image_url="test.jpg")
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    
    # Create translation first
    from domain.models.product import ProductTranslation
    translation = ProductTranslation(
        store_id=test_store.id,
        product_id=product.id,
        language_code="fr",
        name="Produit Test"
    )
    db_session.add(translation)
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/products/{product.id}/translations/fr",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204


def test_create_category_translation(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test creating category translation."""
    category = Category(store_id=test_store.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    response = client.post(
        f"/api/v1/categories/{category.id}/translations",
        json={"language_code": "fr", "name": "Catégorie Test"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["language_code"] == "fr"
    assert data["name"] == "Catégorie Test"


def test_delete_category_translation(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test deleting category translation."""
    category = Category(store_id=test_store.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    
    # Create translation first
    from domain.models.category import CategoryTranslation
    translation = CategoryTranslation(
        store_id=test_store.id,
        category_id=category.id,
        language_code="fr",
        name="Catégorie Test"
    )
    db_session.add(translation)
    db_session.commit()
    
    response = client.delete(
        f"/api/v1/categories/{category.id}/translations/fr",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204


def test_update_store_languages(client: TestClient, db_session: Session, admin_token: str, test_store):
    """Test updating store languages."""
    response = client.put(
        f"/api/v1/stores/{test_store.id}/languages",
        json={
            "default_language": "fr",
            "supported_languages": "en,fr,zh"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["default_language"] == "fr"
    assert data["supported_languages"] == "en,fr,zh"
