"""
API tests for product options endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product


@pytest.mark.api
class TestProductOptionEndpoints:
    """Test product option API endpoints."""
    
    async def test_get_product_options(self, async_client: AsyncClient, admin_headers, test_product):
        """Test getting product options."""
        response = await async_client.get(
            f"/api/v1/products/{test_product.id}/options",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_create_product_option(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test creating product option."""
        response = await async_client.post(
            "/api/v1/products/{}/options".format(test_product.id),
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "product_id": test_product.id,
                "name": "Size",
                "selection_type": "single",
                "is_required": True,
                "min_select": 1,
                "max_select": 1
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data or "data" in data
    
    async def test_add_option_value(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test adding option value."""
        from domain.models.product import ProductOption
        
        # Create option first
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single",
            is_required=True
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        response = await async_client.post(
            f"/api/v1/product-options/{option.id}/values",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "option_id": option.id,
                "name": "Large",
                "price_delta": 2.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 201
    
    async def test_update_product_option(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test updating product option."""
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
        
        response = await async_client.put(
            f"/api/v1/product-options/{option.id}",
            headers=admin_headers,
            json={
                "name": "Updated Size",
                "is_required": False
            }
        )
        
        assert response.status_code == 200
    
    async def test_delete_product_option(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test deleting product option."""
        from domain.models.product import ProductOption
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="To Delete",
            selection_type="single"
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        response = await async_client.delete(
            f"/api/v1/product-options/{option.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_create_product_option_direct(self, async_client: AsyncClient, admin_headers, test_store, test_product):
        """Test creating product option via direct endpoint (lines 30-41)."""
        response = await async_client.post(
            "/api/v1/product-options/",
            headers=admin_headers,
            json={
                "store_id": test_store.id,
                "product_id": test_product.id,
                "name": "Size Direct",
                "selection_type": "single",
                "is_required": True,
                "min_select": 1,
                "max_select": 1,
                "sort_order": 1
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "id" in data or "data" in data
    
    async def test_update_option_value(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test updating option value (lines 105-113)."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single",
            is_required=True
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="Large",
            price_delta=2.0,
            is_active=True
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        response = await async_client.put(
            f"/api/v1/product-options/values/{value.id}",
            headers=admin_headers,
            json={
                "name": "Updated Large",
                "price_delta": 3.0,
                "is_active": True,
                "sort_order": 1
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("name") == "Updated Large" or (isinstance(data, dict) and "data" in data)
    
    async def test_delete_option_value(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test deleting option value (lines 123-125)."""
        from domain.models.product import ProductOption, ProductOptionValue
        
        option = ProductOption(
            store_id=test_store.id,
            product_id=test_product.id,
            name="Size",
            selection_type="single",
            is_required=True
        )
        db_session.add(option)
        db_session.commit()
        db_session.refresh(option)
        
        value = ProductOptionValue(
            store_id=test_store.id,
            option_id=option.id,
            name="To Delete",
            price_delta=0,
            is_active=True
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        response = await async_client.delete(
            f"/api/v1/product-options/values/{value.id}",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]