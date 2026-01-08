"""
API tests for translation endpoints.
"""
import pytest
from httpx import AsyncClient
from tests.fixtures.database import test_store, test_product, test_category


@pytest.mark.api
class TestTranslationEndpoints:
    """Test translation API endpoints."""
    
    async def test_get_product_translations(self, async_client: AsyncClient, admin_headers, test_product):
        """Test getting product translations."""
        response = await async_client.get(
            f"/api/v1/products/{test_product.id}/translations",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list) or "data" in data
    
    async def test_create_product_translation(self, async_client: AsyncClient, admin_headers, test_product):
        """Test creating product translation."""
        response = await async_client.post(
            f"/api/v1/products/{test_product.id}/translations",
            headers=admin_headers,
            json={
                "store_id": test_product.store_id,
                "product_id": test_product.id,
                "language_code": "fr",
                "name": "Produit Test",
                "description": "Description en français"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_delete_product_translation(self, async_client: AsyncClient, admin_headers, test_product, db_session):
        """Test deleting product translation."""
        from domain.models.product import ProductTranslation
        
        translation = ProductTranslation(
            store_id=test_product.store_id,
            product_id=test_product.id,
            language_code="fr",
            name="Test FR"
        )
        db_session.add(translation)
        db_session.commit()
        db_session.refresh(translation)
        
        response = await async_client.delete(
            f"/api/v1/products/{test_product.id}/translations/fr",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_category_translations(self, async_client: AsyncClient, admin_headers, test_category):
        """Test getting category translations."""
        response = await async_client.get(
            f"/api/v1/categories/{test_category.id}/translations",
            headers=admin_headers
        )
        
        assert response.status_code == 200
    
    async def test_create_category_translation(self, async_client: AsyncClient, admin_headers, test_category):
        """Test creating category translation."""
        response = await async_client.post(
            f"/api/v1/categories/{test_category.id}/translations",
            headers=admin_headers,
            json={
                "store_id": test_category.store_id,
                "category_id": test_category.id,
                "language_code": "fr",
                "name": "Catégorie Test"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_delete_category_translation(self, async_client: AsyncClient, admin_headers, test_category, db_session):
        """Test deleting category translation."""
        from domain.models.category import CategoryTranslation
        
        translation = CategoryTranslation(
            store_id=test_category.store_id,
            category_id=test_category.id,
            language_code="fr",
            name="Test FR"
        )
        db_session.add(translation)
        db_session.commit()
        
        response = await async_client.delete(
            f"/api/v1/categories/{test_category.id}/translations/fr",
            headers=admin_headers
        )
        
        assert response.status_code in [200, 204]
    
    async def test_get_product_option_translations(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test getting product option translations."""
        from domain.models.product import ProductOption
        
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
        
        response = await async_client.get(
            f"/api/v1/product-options/{option.id}/translations",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_product_option_translation(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test creating product option translation."""
        from domain.models.product import ProductOption
        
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
            f"/api/v1/product-options/{option.id}/translations",
            headers=admin_headers,
            json={
                "language_code": "fr",
                "name": "Taille"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_get_product_option_value_translations(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test getting product option value translations."""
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
            price_delta=0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        response = await async_client.get(
            f"/api/v1/product-option-values/{value.id}/translations",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_product_option_value_translation(self, async_client: AsyncClient, admin_headers, test_store, test_product, db_session):
        """Test creating product option value translation."""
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
            price_delta=0
        )
        db_session.add(value)
        db_session.commit()
        db_session.refresh(value)
        
        response = await async_client.post(
            f"/api/v1/product-option-values/{value.id}/translations",
            headers=admin_headers,
            json={
                "language_code": "fr",
                "name": "Grand"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_get_discount_translations(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test getting discount translations."""
        from domain.models.discount import Discount
        from decimal import Decimal
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        response = await async_client.get(
            f"/api/v1/discounts/{discount.id}/translations",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_discount_translation(self, async_client: AsyncClient, admin_headers, test_store, db_session):
        """Test creating discount translation."""
        from domain.models.discount import Discount
        from decimal import Decimal
        
        discount = Discount(
            store_id=test_store.id,
            name="Test Discount",
            type="percent",
            value=Decimal("10.00"),
            is_active=True
        )
        db_session.add(discount)
        db_session.commit()
        db_session.refresh(discount)
        
        response = await async_client.post(
            f"/api/v1/discounts/{discount.id}/translations",
            headers=admin_headers,
            json={
                "language_code": "fr",
                "name": "Remise Test"
            }
        )
        
        assert response.status_code in [200, 201]
    
    async def test_get_store_languages(self, async_client: AsyncClient, admin_headers, test_store):
        """Test getting store languages."""
        response = await async_client.get(
            f"/api/v1/stores/{test_store.id}/languages",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "default_language" in data or "data" in data
    
    async def test_get_store_languages_not_found(self, async_client: AsyncClient, admin_headers):
        """Test getting store languages for non-existent store (line 217)."""
        response = await async_client.get(
            "/api/v1/stores/99999/languages",
            headers=admin_headers
        )
        
        assert response.status_code == 404
    
    async def test_update_store_languages(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store languages."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/languages",
            headers=admin_headers,
            json={
                "default_language": "en",
                "supported_languages": "en,fr,zh"  # String format as per schema
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "default_language" in data or "data" in data
        if "data" in data:
            assert data["data"]["default_language"] == "en"
        else:
            assert data["default_language"] == "en"
    
    async def test_update_store_languages_not_found(self, async_client: AsyncClient, admin_headers):
        """Test updating store languages for non-existent store (line 235)."""
        response = await async_client.put(
            "/api/v1/stores/99999/languages",
            headers=admin_headers,
            json={
                "default_language": "en",
                "supported_languages": "en,fr,zh"  # String format as per schema
            }
        )
        
        assert response.status_code == 404
    
    async def test_update_store_languages_without_supported(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store languages without supported_languages (skips line 239)."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/languages",
            headers=admin_headers,
            json={
                "default_language": "fr"
                # supported_languages is None/not provided
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "default_language" in data or "data" in data
    
    async def test_update_store_languages_with_supported(self, async_client: AsyncClient, admin_headers, test_store):
        """Test updating store languages with supported_languages (line 239)."""
        response = await async_client.put(
            f"/api/v1/stores/{test_store.id}/languages",
            headers=admin_headers,
            json={
                "default_language": "en",
                "supported_languages": "en,fr,zh"  # Provide supported_languages to hit line 239
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "default_language" in data or "data" in data