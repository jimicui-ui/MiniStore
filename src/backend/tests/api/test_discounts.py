"""
API tests for discount endpoints.
"""
import pytest
from datetime import datetime, timedelta
from domain.models.discount import Discount


def test_create_discount_requires_admin(client, test_store):
    """Test that creating discount requires admin role."""
    response = client.post("/api/v1/discounts", json={
        "store_id": test_store.id,
        "name": "Test Discount",
        "type": "percentage",
        "value": 10.0,
        "is_active": True
    })
    assert response.status_code == 401


def test_create_discount_success(client, test_store, admin_token):
    """Test successful discount creation."""
    response = client.post(
        "/api/v1/discounts",
        json={
            "store_id": test_store.id,
            "name": "Test Discount",
            "type": "percent",
            "value": 10.0,
            "is_active": True,
            "start_at": (datetime.now() - timedelta(days=1)).isoformat(),
            "end_at": (datetime.now() + timedelta(days=30)).isoformat()
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Discount"
    assert data["type"] == "percent"
    # Value may be returned as string or number
    assert float(data["value"]) == 10.0


def test_list_discounts_requires_auth(client):
    """Test that listing discounts requires authentication."""
    response = client.get("/api/v1/discounts")
    assert response.status_code == 401


def test_list_discounts_success(client, test_store, auth_token):
    """Test successful discount listing."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.get(
        f"/api/v1/discounts?store_id={test_store.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_get_discount_requires_auth(client):
    """Test that getting discount requires authentication."""
    response = client.get("/api/v1/discounts/1")
    assert response.status_code == 401


def test_get_discount_success(client, test_store, auth_token):
    """Test successful discount retrieval."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.get(
        f"/api/v1/discounts/{discount.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == discount.id
    assert data["name"] == "Test Discount"


def test_update_discount_requires_admin(client, test_store, auth_token):
    """Test that updating discount requires admin role."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.put(
        f"/api/v1/discounts/{discount.id}",
        json={"name": "Updated Discount", "type": "fixed", "value": 5.0, "is_active": True},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_update_discount_success(client, test_store, admin_token):
    """Test successful discount update."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.put(
        f"/api/v1/discounts/{discount.id}",
        json={"name": "Updated Discount", "type": "fixed", "value": 5.0, "is_active": True},
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Discount"
    assert data["type"] == "fixed"
    # Value may be returned as string or number
    assert float(data["value"]) == 5.0


def test_delete_discount_requires_admin(client, test_store, auth_token):
    """Test that deleting discount requires admin role."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.delete(
        f"/api/v1/discounts/{discount.id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403  # Forbidden for non-admin


def test_delete_discount_success(client, test_store, admin_token):
    """Test successful discount deletion."""
    from domain.models.discount import Discount
    from api.dependencies import get_db
    db = next(get_db())
    
    discount = Discount(
        store_id=test_store.id,
        name="Test Discount",
        type="percentage",
        value=10.0,
        is_active=True
    )
    db.add(discount)
    db.commit()
    db.refresh(discount)
    
    response = client.delete(
        f"/api/v1/discounts/{discount.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 204

