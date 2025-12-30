"""
Integration test script to call API endpoints and save data to the database.
This test makes actual HTTP requests to a running server.
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_api_save_data():
    """
    Test API endpoints to save data to the database.
    This function:
    1. Logs in to get an access token
    2. Gets store information
    3. Creates a category
    4. Creates a product
    5. Verifies the data was saved
    """
    print("=" * 60)
    print("Testing MiniStore API - Save Data to Database")
    print("=" * 60)
    
    # Step 1: Login to get access token
    print("\n1. Logging in...")
    # Try different email formats since .local might not be accepted
    login_attempts = [
        {"email": "admin@example.com", "password": "admin123"},
        {"email": "admin@ministore.local", "password": "admin123"},
        {"email": "admin@test.com", "password": "admin123"},
    ]
    
    access_token = None
    for login_data in login_attempts:
        print(f"   Trying: {login_data['email']}")
    
        try:
            response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
            print(f"      Status Code: {response.status_code}")
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data.get("access_token")
                print(f"   [OK] Login successful with {login_data['email']}!")
                print(f"   Access Token: {access_token[:50]}...")
                break
            else:
                print(f"      Failed: {response.status_code}")
                if response.status_code != 422:  # Don't show validation errors for all attempts
                    error_detail = response.json().get("detail", "Unknown error")
                    if isinstance(error_detail, list) and error_detail:
                        error_detail = error_detail[0].get("msg", str(error_detail))
                    print(f"      Error: {error_detail}")
        except Exception as e:
            print(f"      Exception: {e}")
            continue
    
    if not access_token:
        print(f"   [ERROR] All login attempts failed!")
        print("   Note: You may need to create a user in the database first.")
        print("   Check the seed data script or create a user via database directly.")
        health_response = requests.get("http://localhost:8000/health")
        print(f"   Server health: {health_response.json()}")
        return
    
    # Set up headers with authentication token
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Get store ID (assuming store ID is 1)
    print("\n2. Getting store information...")
    try:
        store_response = requests.get(f"{BASE_URL}/stores/1", headers=headers)
        if store_response.status_code == 200:
            store = store_response.json()
            store_id = store["id"]
            print(f"   [OK] Store found: {store['name']} (ID: {store_id})")
        else:
            print(f"   [ERROR] Could not get store: {store_response.status_code}")
            print(f"   Response: {store_response.text}")
            store_id = 1  # Try with default ID
            print(f"   Using default store_id: {store_id}")
    except Exception as e:
        print(f"   [ERROR] Error getting store: {e}")
        store_id = 1  # Try with default ID
        print(f"   Using default store_id: {store_id}")
    
    # Step 3: Create a category
    print("\n3. Creating a category...")
    category_data = {
        "store_id": store_id,
        "name": "Test Category",
        "sort_order": 1,
        "is_active": True
    }
    
    try:
        category_response = requests.post(
            f"{BASE_URL}/categories",
            json=category_data,
            headers=headers
        )
        print(f"   Status Code: {category_response.status_code}")
        
        if category_response.status_code == 201:
            category = category_response.json()
            category_id = category["id"]
            print(f"   [OK] Category created successfully!")
            print(f"   Category ID: {category_id}")
            print(f"   Category Name: {category['name']}")
        else:
            print(f"   [ERROR] Failed to create category: {category_response.status_code}")
            print(f"   Response: {category_response.text}")
            # Try to get existing categories
            categories_response = requests.get(
                f"{BASE_URL}/categories?store_id={store_id}",
                headers=headers
            )
            if categories_response.status_code == 200:
                categories = categories_response.json()
                if categories:
                    category_id = categories[0]["id"]
                    print(f"   Using existing category ID: {category_id}")
                else:
                    category_id = None
            else:
                category_id = None
    except Exception as e:
        print(f"   [ERROR] Error creating category: {e}")
        category_id = None
    
    # Step 4: Create a product
    if category_id:
        print("\n4. Creating a product...")
        product_data = {
            "store_id": store_id,
            "name": "Test Product",
            "base_price": "9.99",
            "category_id": category_id,
            "sku": "TEST-001",
            "description": "This is a test product created via API",
            "is_active": True,
            "image_url": ""
        }
        
        try:
            product_response = requests.post(
                f"{BASE_URL}/products",
                json=product_data,
                headers=headers
            )
            print(f"   Status Code: {product_response.status_code}")
            
            if product_response.status_code == 201:
                product = product_response.json()
                print(f"   [OK] Product created successfully!")
                print(f"   Product ID: {product['id']}")
                print(f"   Product Name: {product['name']}")
                print(f"   Product Price: ${product['base_price']}")
                print(f"   Product SKU: {product.get('sku', 'N/A')}")
            else:
                print(f"   [ERROR] Failed to create product: {product_response.status_code}")
                print(f"   Response: {product_response.text}")
        except Exception as e:
            print(f"   [ERROR] Error creating product: {e}")
    else:
        print("\n4. Skipping product creation (no category available)")
    
    # Step 5: Verify data was saved by listing products
    print("\n5. Verifying data was saved...")
    try:
        products_response = requests.get(
            f"{BASE_URL}/products?store_id={store_id}",
            headers=headers
        )
        if products_response.status_code == 200:
            products_data = products_response.json()
            if "data" in products_data:
                products = products_data["data"]
                total = products_data.get("pagination", {}).get("total", 0)
                print(f"   [OK] Found {total} product(s) in database")
                if products:
                    print(f"   Latest product: {products[0]['name']} (ID: {products[0]['id']})")
            else:
                products = products_data
                print(f"   [OK] Found {len(products)} product(s) in database")
        else:
            print(f"   [ERROR] Could not list products: {products_response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Error listing products: {e}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_api_save_data()

