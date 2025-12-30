"""
API tests for inventory endpoints.
"""
import pytest
from domain.models.inventory import InventoryItem, InventoryMovement
from domain.models.product import Product


def test_list_inventory_items_requires_admin(client, test_store):
    """Test that listing inventory items requires admin role."""
    response = client.get("/api/v1/inventory/items")
    assert response.status_code == 401


def test_list_inventory_items_success(client, test_store, admin_token):
    """Test successful inventory items listing."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.get(
        f"/api/v1/inventory/items?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_get_inventory_item_requires_admin(client):
    """Test that getting inventory item requires admin role."""
    response = client.get("/api/v1/inventory/items/1")
    assert response.status_code == 401


def test_get_inventory_item_success(client, test_store, admin_token):
    """Test successful inventory item retrieval."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.get(
        f"/api/v1/inventory/items/{item.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == item.id
    assert data["on_hand_qty"] == 100


def test_update_inventory_item_requires_admin(client, test_store, auth_token):
    """Test that updating inventory item requires admin role."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.put(
        f"/api/v1/inventory/items/{item.id}",
        json={"on_hand_qty": 150, "reorder_level": 30},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_inventory_item_success(client, test_store, admin_token):
    """Test successful inventory item update."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.put(
        f"/api/v1/inventory/items/{item.id}",
        json={"on_hand_qty": 150, "reorder_level": 30},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["on_hand_qty"] == 150
    assert data["reorder_level"] == 30


def test_adjust_inventory_requires_admin(client, test_store, auth_token):
    """Test that adjusting inventory requires admin role."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.post(
        f"/api/v1/inventory/items/{item.id}/adjust",
        json={"quantity_delta": -10, "reason": "Sale"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_adjust_inventory_success(client, test_store, admin_token):
    """Test successful inventory adjustment."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.post(
        f"/api/v1/inventory/items/{item.id}/adjust",
        json={"quantity_delta": -10, "reason": "Sale"},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert "quantity_delta" in data
    assert data["reason"] == "Sale"


def test_list_inventory_movements_requires_admin(client):
    """Test that listing inventory movements requires admin role."""
    response = client.get("/api/v1/inventory/movements")
    assert response.status_code == 401


def test_list_inventory_movements_success(client, test_store, admin_token):
    """Test successful inventory movements listing."""
    response = client.get(
        f"/api/v1/inventory/movements?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_product_inventory_requires_auth(client, test_store):
    """Test that getting product inventory requires authentication."""
    response = client.get(f"/api/v1/inventory/products/1/inventory?store_id={test_store.id}")
    assert response.status_code == 401


def test_get_product_inventory_success(client, test_store, auth_token):
    """Test successful product inventory retrieval."""
    from domain.models.product import Product
    from domain.models.inventory import InventoryItem
    from api.dependencies import get_db
    db = next(get_db())
    
    product = Product(
        store_id=test_store.id,
        name="Test Product",
        base_price=10.00,
        image_url="test.jpg",
        is_active=True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    
    item = InventoryItem(
        store_id=test_store.id,
        product_id=product.id,
        on_hand_qty=100,
        reorder_level=20
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    response = client.get(
        f"/api/v1/inventory/products/{product.id}/inventory?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data is not None
    assert data["product_id"] == product.id

