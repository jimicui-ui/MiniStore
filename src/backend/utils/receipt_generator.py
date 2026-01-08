"""
Receipt generation utilities for plain text format (receipt printer).
"""
from decimal import Decimal
from datetime import datetime
from typing import Optional
from domain.models.order import Order


# Receipt printer widths in characters (typical thermal printer widths)
# 58mm = ~48 chars, 80mm = ~64 chars, 112mm = ~80 chars
RECEIPT_WIDTHS = {
    58: 48,   # 2" width (58mm) - 48 characters
    80: 64,   # 3" width (80mm) - 64 characters (most common)
    112: 80,  # 4" width (112mm) - 80 characters
}


def get_receipt_width(printer_width_mm: Optional[int] = None) -> int:
    """Get receipt width in characters based on printer width."""
    if printer_width_mm and printer_width_mm in RECEIPT_WIDTHS:
        return RECEIPT_WIDTHS[printer_width_mm]
    # Default to 80mm (64 characters) if not specified
    return RECEIPT_WIDTHS[80]


def center_text(text: str, width: int) -> str:
    """Center text within given width."""
    if len(text) >= width:
        return text[:width]
    padding = (width - len(text)) // 2
    return " " * padding + text + " " * (width - len(text) - padding)


def format_line(left: str, right: str, width: int) -> str:
    """Format a line with left and right aligned text."""
    left = left[:width - len(right) - 1] if len(left) + len(right) + 1 > width else left
    spaces = width - len(left) - len(right)
    return left + " " * spaces + right


def format_currency(amount: Decimal) -> str:
    """Format decimal amount as currency string."""
    return f"${amount:.2f}"


def generate_receipt_text(
    order: Order,
    language: str = "en",
    printer_width_mm: Optional[int] = None
) -> str:
    """
    Generate plain text receipt formatted for receipt printer.
    
    Args:
        order: Order object
        language: Language code (for future i18n support)
        printer_width_mm: Printer width in mm (58, 80, or 112)
    
    Returns:
        Plain text receipt string
    """
    width = get_receipt_width(printer_width_mm)
    lines = []
    
    # Header separator
    lines.append("=" * width)
    
    # Store name (centered)
    store = order.store
    store_name = store.name[:width] if len(store.name) > width else store.name
    lines.append(center_text(store_name, width))
    
    # Store info
    if store.address:
        addr = store.address[:width]
        lines.append(center_text(addr, width))
    if store.phone:
        phone = store.phone[:width]
        lines.append(center_text(phone, width))
    if store.email:
        email = store.email[:width]
        lines.append(center_text(email, width))
    
    lines.append("=" * width)
    lines.append("")
    
    # Order info
    lines.append(format_line("Order #:", order.order_number, width))
    lines.append(format_line("Date:", order.created_at.strftime('%Y-%m-%d %H:%M:%S'), width))
    
    if order.table_id and order.table:
        lines.append(format_line("Table:", order.table.name_or_number, width))
    
    if order.customer_name:
        lines.append(format_line("Customer:", order.customer_name[:width-10], width))
    
    lines.append("-" * width)
    lines.append("")
    
    # Items header
    lines.append(format_line("Item", "Price", width))
    lines.append("-" * width)
    
    # Items
    for item in order.items:
        # Item name and quantity
        item_name = f"{item.product_name_snapshot} x{item.quantity}"
        if len(item_name) > width - 12:  # Reserve space for price
            item_name = item_name[:width - 15] + "..."
        lines.append(item_name)
        
        # Options
        if item.options:
            for option in item.options:
                opt_text = f"  + {option.option_name_snapshot}: {option.value_name_snapshot}"
                if len(opt_text) > width:
                    opt_text = opt_text[:width-3] + "..."
                lines.append(opt_text)
        
        # Item price (right aligned)
        price_text = format_currency(item.line_total)
        lines.append(format_line("", price_text, width))
        lines.append("")
    
    lines.append("-" * width)
    
    # Totals
    lines.append(format_line("Subtotal:", format_currency(order.subtotal_amount), width))
    
    if order.discount_amount > 0:
        lines.append(format_line("Discount:", f"-{format_currency(order.discount_amount)}", width))
    
    if order.tax_amount > 0:
        lines.append(format_line("Tax:", format_currency(order.tax_amount), width))
    
    lines.append("=" * width)
    lines.append(format_line("TOTAL:", format_currency(order.total_amount), width))
    lines.append("=" * width)
    lines.append("")
    
    # Payment info
    if order.payments:
        lines.append("Payment:")
        for payment in order.payments:
            method = payment.method.title()
            amount = format_currency(payment.amount)
            lines.append(format_line(f"  {method}:", amount, width))
        lines.append("")
    
    # Footer
    lines.append(center_text("Thank you for your order!", width))
    lines.append("")
    lines.append("=" * width)
    
    return "\n".join(lines)


def generate_receipt_html(order: Order, language: str = "en") -> str:
    """
    Generate receipt HTML content (for web display).
    Kept for backward compatibility with existing HTML endpoint.
    """
    # Simple HTML version for web display
    text_receipt = generate_receipt_text(order, language)
    # Convert plain text to HTML with <pre> tag to preserve formatting
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Receipt - {order.order_number}</title>
    <style>
        body {{ font-family: monospace; margin: 20px; }}
        pre {{ white-space: pre-wrap; word-wrap: break-word; }}
    </style>
</head>
<body>
    <pre>{text_receipt}</pre>
</body>
</html>"""
    return html_content
