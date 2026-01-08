"""
Factory functions for creating test data.
"""
from datetime import datetime, timedelta
from typing import Optional
from faker import Faker

fake = Faker()


def create_store_data(**kwargs):
    """Create test store data."""
    return {
        "name": kwargs.get("name", fake.company()),
        "timezone": kwargs.get("timezone", "America/New_York"),
        "currency": kwargs.get("currency", "USD"),
        "tax_rate": kwargs.get("tax_rate", 0.10),
        "is_open": kwargs.get("is_open", True),
        "default_language": kwargs.get("default_language", "en"),
        "supported_languages": kwargs.get("supported_languages", ["en", "fr", "zh"]),
        "receipt_printer_width": kwargs.get("receipt_printer_width", 80),
        "address": kwargs.get("address", fake.address()),
        "phone": kwargs.get("phone", fake.phone_number()),
        "email": kwargs.get("email", fake.email()),
        **kwargs
    }


def create_user_data(**kwargs):
    """Create test user data."""
    return {
        "email": kwargs.get("email", fake.email()),
        "display_name": kwargs.get("display_name", fake.name()),
        "password": kwargs.get("password", "TestPassword123!"),
        "status": kwargs.get("status", "active"),
        **kwargs
    }


def create_category_data(**kwargs):
    """Create test category data."""
    return {
        "name": kwargs.get("name", fake.word().title()),
        "sort_order": kwargs.get("sort_order", 1),
        "is_active": kwargs.get("is_active", True),
        **kwargs
    }


def create_product_data(**kwargs):
    """Create test product data."""
    return {
        "name": kwargs.get("name", fake.word().title()),
        "description": kwargs.get("description", fake.text()),
        "base_price": kwargs.get("base_price", 10.00),
        "is_active": kwargs.get("is_active", True),
        "image_url": kwargs.get("image_url", ""),  # Empty string instead of None for NOT NULL constraint
        **kwargs
    }


def create_order_data(**kwargs):
    """Create test order data."""
    return {
        "order_type": kwargs.get("order_type", "walk-in"),
        "source": kwargs.get("source", "cashier"),
        "customer_name": kwargs.get("customer_name", fake.name()),
        "customer_email": kwargs.get("customer_email", fake.email()),
        "customer_phone": kwargs.get("customer_phone", fake.phone_number()),
        "notes": kwargs.get("notes", None),
        **kwargs
    }


def create_order_item_data(**kwargs):
    """Create test order item data."""
    return {
        "quantity": kwargs.get("quantity", 1),
        "unit_price": kwargs.get("unit_price", 10.00),
        "notes": kwargs.get("notes", None),
        **kwargs
    }


def create_discount_data(**kwargs):
    """Create test discount data."""
    start_at = kwargs.get("start_at", datetime.now() - timedelta(days=1))
    end_at = kwargs.get("end_at", datetime.now() + timedelta(days=1))
    
    return {
        "name": kwargs.get("name", fake.word().title()),
        "type": kwargs.get("type", "percent"),
        "value": kwargs.get("value", 10.0),
        "is_active": kwargs.get("is_active", True),
        "start_at": start_at,
        "end_at": end_at,
        **kwargs
    }


def create_payment_data(**kwargs):
    """Create test payment data."""
    return {
        "status": kwargs.get("status", "paid"),
        "method": kwargs.get("method", "cash"),
        "amount": kwargs.get("amount", 10.00),
        "currency": kwargs.get("currency", "USD"),
        "reference": kwargs.get("reference", None),
        **kwargs
    }


def create_table_data(**kwargs):
    """Create test dining table data."""
    return {
        "name_or_number": kwargs.get("name_or_number", fake.bothify("Table ##")),
        "area": kwargs.get("area", fake.word().title()),
        "capacity": kwargs.get("capacity", 4),
        "is_active": kwargs.get("is_active", True),
        **kwargs
    }
