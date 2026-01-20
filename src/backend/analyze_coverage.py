"""
Script to analyze API endpoint test coverage.
"""
import os
import re
from pathlib import Path

# Get all route files
routes_dir = Path("api/routes")
test_dir = Path("tests/api")

# Map route files to test files
route_to_test = {
    "auth.py": "test_auth.py",
    "orders.py": "test_orders.py",
    "payments.py": "test_payments.py",
    "stores.py": "test_stores.py",
    "discounts.py": "test_discounts.py",
    "fulfillment.py": "test_fulfillment.py",
    "files.py": "test_files.py",
    "products.py": "test_products.py",
    "categories.py": "test_categories.py",
    "users.py": "test_users.py",
    "receipts.py": "test_receipts.py",
    "tables.py": "test_tables.py",
    "qr.py": "test_qr.py",
    "store_branding.py": "test_store_branding.py",
    "product_options.py": "test_product_options.py",
    "order_items.py": "test_order_items.py",
    "ui_labels.py": "test_ui_labels.py",
    "backofhouse.py": "test_backofhouse.py",
    "translations.py": "test_translations.py",
    "reports.py": "test_reports.py",
    "orders_fulfillment.py": "test_fulfillment.py",  # Same test file
}

# Extract endpoints from route files
def extract_endpoints(route_file):
    """Extract endpoint definitions from a route file."""
    endpoints = []
    content = route_file.read_text()
    
    # Find all @router decorators with HTTP methods
    pattern = r'@router\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']'
    matches = re.findall(pattern, content)
    
    for method, path in matches:
        endpoints.append((method.upper(), path))
    
    return endpoints

# Extract tested endpoints from test files
def extract_tested_endpoints(test_file):
    """Extract endpoints tested in a test file."""
    if not test_file.exists():
        return []
    
    endpoints = []
    content = test_file.read_text()
    
    # Find all API calls in tests
    pattern = r'async_client\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']'
    matches = re.findall(pattern, content)
    
    for method, path in matches:
        endpoints.append((method.upper(), path))
    
    return endpoints

# Analyze coverage
print("=" * 80)
print("API ENDPOINT TEST COVERAGE ANALYSIS")
print("=" * 80)

total_endpoints = 0
tested_endpoints = 0
missing_tests = []

for route_file in sorted(routes_dir.glob("*.py")):
    if route_file.name == "__init__.py":
        continue
    
    print(f"\n{route_file.name}:")
    print("-" * 80)
    
    endpoints = extract_endpoints(route_file)
    total_endpoints += len(endpoints)
    
    # Find corresponding test file
    test_file_name = route_to_test.get(route_file.name)
    if not test_file_name:
        print(f"  [WARNING] No test file mapping found!")
        missing_tests.extend([(route_file.name, ep) for ep in endpoints])
        continue
    
    test_file = test_dir / test_file_name
    tested = extract_tested_endpoints(test_file)
    
    print(f"  Endpoints defined: {len(endpoints)}")
    print(f"  Endpoints tested: {len(tested)}")
    
    # Check each endpoint
    for method, path in endpoints:
        # Normalize path (remove prefix if present)
        normalized_path = path
        if normalized_path.startswith("/api/v1/"):
            normalized_path = normalized_path[8:]
        elif normalized_path.startswith("/"):
            normalized_path = normalized_path[1:]
        
        # Check if tested (fuzzy match)
        is_tested = any(
            (m == method and (p == path or p.endswith(path) or path in p))
            for m, p in tested
        )
        
        if not is_tested:
            print(f"  [MISSING] {method} {path}")
            missing_tests.append((route_file.name, (method, path)))
        else:
            print(f"  [OK] {method} {path}")
    
    tested_endpoints += len([ep for ep in endpoints if any(
        (m == ep[0] and (p == ep[1] or p.endswith(ep[1]) or ep[1] in p))
        for m, p in tested
    )])

# Check main.py endpoints
main_file = Path("api/main.py")
if main_file.exists():
    content = main_file.read_text()
    main_endpoints = []
    if '@app.get("/")' in content:
        main_endpoints.append(("GET", "/"))
    if '@app.get("/health")' in content:
        main_endpoints.append(("GET", "/health"))
    
    total_endpoints += len(main_endpoints)
    # Check if tested in test_main.py
    test_main = Path("tests/unit/api/test_main.py")
    if test_main.exists():
        tested_main = extract_tested_endpoints(test_main)
        for method, path in main_endpoints:
            is_tested = any(m == method and path in p for m, p in tested_main)
            if is_tested:
                tested_endpoints += 1
                print(f"\n[OK] Main endpoint tested: {method} {path}")
            else:
                missing_tests.append(("main.py", (method, path)))
                print(f"\n[MISSING] Main endpoint missing: {method} {path}")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total endpoints: {total_endpoints}")
print(f"Tested endpoints: {tested_endpoints}")
print(f"Missing tests: {len(missing_tests)}")
print(f"Coverage: {(tested_endpoints/total_endpoints*100):.1f}%")

if missing_tests:
    print("\nMissing tests:")
    for file, (method, path) in missing_tests:
        print(f"  - {file}: {method} {path}")
