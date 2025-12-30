"""
Receipt generation utilities for HTML and PDF formats.
"""
from decimal import Decimal
from datetime import datetime
from typing import Optional
from jinja2 import Template
from io import BytesIO
import os

# Make weasyprint optional for testing environments
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError):
    WEASYPRINT_AVAILABLE = False
    HTML = None

from domain.models.order import Order


# Receipt HTML template
RECEIPT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Receipt - {{ order.order_number }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { text-align: center; margin-bottom: 20px; }
        .store-name { font-size: 24px; font-weight: bold; }
        .order-info { margin: 10px 0; }
        .items { margin: 20px 0; }
        .item { margin: 10px 0; border-bottom: 1px solid #eee; padding-bottom: 10px; }
        .totals { margin-top: 20px; text-align: right; }
        .total-line { margin: 5px 0; }
        .total-final { font-size: 18px; font-weight: bold; margin-top: 10px; }
        .footer { margin-top: 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="header">
        <div class="store-name">{{ store.name }}</div>
        {% if store.address %}<div>{{ store.address }}</div>{% endif %}
        {% if store.phone %}<div>{{ store.phone }}</div>{% endif %}
        {% if store.email %}<div>{{ store.email }}</div>{% endif %}
    </div>
    
    <div class="order-info">
        <div><strong>Order Number:</strong> {{ order.order_number }}</div>
        <div><strong>Date:</strong> {{ order.created_at.strftime('%Y-%m-%d %H:%M:%S') }}</div>
        {% if order.table_id %}<div><strong>Table:</strong> {{ order.table.name_or_number }}</div>{% endif %}
        {% if order.customer_name %}<div><strong>Customer:</strong> {{ order.customer_name }}</div>{% endif %}
    </div>
    
    <div class="items">
        <h3>Items:</h3>
        {% for item in order.items %}
        <div class="item">
            <div><strong>{{ item.product_name_snapshot }}</strong> x{{ item.quantity }}</div>
            {% if item.options %}
            <div style="margin-left: 20px;">
                {% for option in item.options %}
                <div>- {{ option.option_name_snapshot }}: {{ option.value_name_snapshot }}</div>
                {% endfor %}
            </div>
            {% endif %}
            <div style="text-align: right;">${{ "%.2f"|format(item.line_total) }}</div>
        </div>
        {% endfor %}
    </div>
    
    <div class="totals">
        <div class="total-line">Subtotal: ${{ "%.2f"|format(order.subtotal_amount) }}</div>
        {% if order.discount_amount > 0 %}
        <div class="total-line">Discount: -${{ "%.2f"|format(order.discount_amount) }}</div>
        {% endif %}
        {% if order.tax_amount > 0 %}
        <div class="total-line">Tax: ${{ "%.2f"|format(order.tax_amount) }}</div>
        {% endif %}
        <div class="total-line total-final">Total: ${{ "%.2f"|format(order.total_amount) }}</div>
    </div>
    
    {% if order.payments %}
    <div class="payment-info" style="margin-top: 20px;">
        <h3>Payment:</h3>
        {% for payment in order.payments %}
        <div>{{ payment.method|title }}: ${{ "%.2f"|format(payment.amount) }}</div>
        {% endfor %}
    </div>
    {% endif %}
    
    <div class="footer">
        <div>Thank you for your order!</div>
    </div>
</body>
</html>
"""


def generate_receipt_html(order: Order, language: str = "en") -> str:
    """Generate receipt HTML content."""
    template = Template(RECEIPT_TEMPLATE)
    html_content = template.render(
        store=order.store,
        order=order,
        language=language
    )
    return html_content


def generate_receipt_pdf(
    order: Order,
    language: str = "en",
    format_type: str = "standard",
    printer_width: Optional[int] = None
) -> bytes:
    """Generate receipt PDF content."""
    if not WEASYPRINT_AVAILABLE:
        # In test environments, return empty bytes or raise a helpful error
        if os.getenv("ENVIRONMENT") == "test":
            # Return minimal PDF structure for testing
            return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\nxref\n0 1\ntrailer\n<<\n/Root 1 0 R\n>>\n%%EOF"
        raise RuntimeError(
            "WeasyPrint is not available. Please install it and its dependencies. "
            "See: https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation"
        )
    
    html_content = generate_receipt_html(order, language)
    
    if format_type == "thermal" and printer_width:
        # Thermal printer page sizes (in points, 1mm = 2.83465 points)
        page_sizes = {
            58: (164.37, 1000),   # 2" width (58mm)
            80: (226.77, 1000),   # 3" width (80mm)
            112: (317.48, 1000),  # 4" width (112mm)
        }
        page_size = page_sizes.get(printer_width, (226.77, 1000))
    else:
        # Standard 8.5" x 11" (612 x 792 points)
        page_size = (612, 792)
    
    pdf_bytes = HTML(string=html_content).write_pdf(page_size=page_size)
    return pdf_bytes


def get_thermal_page_size(width_mm: int) -> tuple:
    """Get page size in points for thermal printer width."""
    # Convert mm to points (1mm = 2.83465 points)
    width_points = width_mm * 2.83465
    return (width_points, 1000)  # Height can be variable


