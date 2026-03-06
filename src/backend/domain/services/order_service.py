"""
Order service for order management and business logic.
Implements all order-related business rules from DEVELOPMENT.md
"""
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List
import random
from email_validator import validate_email, EmailNotValidError
from pytz import timezone as tz
from sqlalchemy.orm import Session

from domain.models.order import Order, OrderItem, OrderItemOption
from domain.models.store import Store, StoreHours
from domain.models.product import Product, ProductOption, ProductOptionValue
from domain.models.dining_table import DiningTable
from domain.models.user import User
from domain.exceptions import ValidationError, NotFoundError, BusinessRuleError


class OrderService:
    """Service for order operations with business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(
        self,
        store_id: int,
        order_type: str,
        items: List[dict],
        user: Optional[User] = None,
        table_id: Optional[int] = None,
        customer_name: Optional[str] = None,
        customer_phone: Optional[str] = None,
        customer_email: Optional[str] = None,
        discount_id: Optional[int] = None,
        notes: Optional[str] = None,
        ignore_store_hours: bool = False
    ) -> Order:
        """
        Create a new order with full validation and business logic.
        
        Args:
            store_id: Store ID
            order_type: Order type (dine-in, takeaway, walk-in, pickup)
            items: List of order items with product_id, quantity, and options
            user: Current user (for determining source)
            table_id: Table ID for dine-in orders
            customer_name: Customer name
            customer_phone: Customer phone
            customer_email: Customer email (required for takeaway)
            discount_id: Optional discount ID
            notes: Order notes
            ignore_store_hours: Allow order creation outside store hours (Admin/Cashier only)
        """
        # Get store
        store = self.db.query(Store).filter(Store.id == store_id).first()
        if not store:
            raise NotFoundError("Store", store_id)
        
        # Validate store hours (unless override)
        if not ignore_store_hours:
            if not self._is_store_open(store):
                raise ValidationError("Store is currently closed")
        
        # Validate order type and required fields
        self._validate_order_type(order_type, table_id, customer_email, store_id)
        
        # Validate and get products
        products_data = self._validate_and_get_products(items, store_id)
        
        # Validate product options
        for item_data, product_data in zip(items, products_data):
            if "options" in item_data:
                self._validate_product_options(
                    product_data["product"].id,
                    item_data["options"],
                    product_data["product"]
                )
        
        # Create order items with calculations
        order_items_data = []
        for item_data, product_data in zip(items, products_data):
            item_calc = self._calculate_order_item(
                product_data["product"],
                item_data["quantity"],
                item_data.get("options", []),
                product_data["product_options"]
            )
            order_items_data.append({
                **item_data,
                **item_calc,
                "product": product_data["product"],
                "product_options": product_data["product_options"]
            })
        
        # Calculate order totals
        subtotal = sum(item["line_subtotal"] for item in order_items_data)
        
        # Validate and calculate discount if provided
        discount_amount = Decimal("0.00")
        if discount_id:
            from domain.services.discount_service import DiscountService
            discount_service = DiscountService(self.db)
            product_ids = [item["product_id"] for item in items]
            discount = discount_service.validate_discount(discount_id, product_ids, store_id)
            discount_amount = discount_service.calculate_discount_amount(discount, subtotal)
        
        tax_amount = self._calculate_tax(subtotal, discount_amount, store.tax_rate)
        total_amount = subtotal - discount_amount + tax_amount
        
        # Determine order source
        source = self._determine_order_source(user)
        
        # Generate order number
        order_number = self._generate_order_number(store.timezone)
        
        # Create order
        order = Order(
            store_id=store_id,
            order_number=order_number,
            source=source,
            order_type=order_type,
            status="New",
            table_id=table_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            notes=notes,
            discount_id=discount_id,
            subtotal_amount=subtotal,
            discount_amount=discount_amount,
            tax_amount=tax_amount,
            total_amount=total_amount
        )
        self.db.add(order)
        self.db.flush()  # Get order.id
        
        # Create order items
        for item_data in order_items_data:
            prod = item_data["product"]
            order_item = OrderItem(
                store_id=store_id,
                order_id=order.id,
                product_id=prod.id,
                product_name_snapshot=prod.name,
                product_description_snapshot=getattr(prod, "description", None) or None,
                unit_price=prod.base_price,
                quantity=item_data["quantity"],
                line_subtotal=item_data["line_subtotal"],
                line_discount=Decimal("0.00"),  # Item-level discount not implemented yet
                line_tax=item_data["line_tax"],
                line_total=item_data["line_total"],
                notes=item_data.get("notes"),
                status="pending"
            )
            self.db.add(order_item)
            self.db.flush()  # Get order_item.id

            # Create order item options
            if "options" in item_data:
                for option_data in item_data["options"]:
                    option_value = item_data["product_options"][option_data["option_id"]]["values"][option_data["value_id"]]
                    order_item_option = OrderItemOption(
                        store_id=store_id,
                        order_item_id=order_item.id,
                        option_name_snapshot=option_value["option_name"],
                        value_name_snapshot=option_value["value_name"],
                        price_delta=option_value["price_delta"],
                        quantity=option_data.get("quantity", 1)
                    )
                    self.db.add(order_item_option)
        
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def get_order(self, order_id: int, include_items: bool = False) -> Order:
        """Get order by ID. If include_items=True, eager-load items so in-memory updates are visible."""
        from sqlalchemy.orm import joinedload
        query = self.db.query(Order).filter(Order.id == order_id)
        if include_items:
            query = query.options(joinedload(Order.items))
        order = query.first()
        if not order:
            raise NotFoundError("Order", order_id)
        return order
    
    def list_orders(
        self,
        store_id: Optional[int] = None,
        status: Optional[str] = None,
        status_in: Optional[str] = None,
        order_type: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        search: Optional[str] = None,
        assigned_to_user_id: Optional[int] = None,
        page: int = 1,
        limit: int = 20,
        include_items: bool = False,
        only_with_items_not_ready: bool = False
    ) -> tuple[List[Order], int]:
        """List orders with filters and pagination.
        created_at is stored in UTC. from_date/to_date are interpreted in the store's
        timezone: start of day 00:00:00 and end of day 23:59:59.999999 in store TZ
        are converted to UTC for filtering.
        only_with_items_not_ready: if True, only return orders that have at least one
        order item with status in (pending, start_making, item_done) - i.e. not yet ready for pickup.
        """
        from datetime import datetime, time
        from sqlalchemy import or_
        from sqlalchemy.orm import joinedload
        from domain.models.fulfillment import FulfillmentTask

        query = self.db.query(Order)

        if store_id:
            query = query.filter(Order.store_id == store_id)
        if assigned_to_user_id is not None:
            query = query.filter(
                Order.fulfillment_tasks.any(
                    FulfillmentTask.assigned_to_user_id == assigned_to_user_id
                )
            )
        if only_with_items_not_ready:
            # Orders where at least one item is still "placed order" or "preparing" (not ready for pickup)
            query = query.filter(
                Order.items.any(
                    OrderItem.status.in_(["pending", "start_making", "item_done"])
                )
            )
        if status_in and status_in.strip():
            status_list = [s.strip() for s in status_in.split(",") if s.strip()]
            if status_list:
                query = query.filter(Order.status.in_(status_list))
        elif status:
            query = query.filter(Order.status == status)
        if order_type:
            query = query.filter(Order.order_type == order_type)

        store = None
        if store_id and (from_date or to_date):
            store = self.db.query(Store).filter(Store.id == store_id).first()

        if from_date:
            d = self._parse_date_only(from_date)
            if d is not None:
                if store:
                    # Start of day 00:00:00 in store TZ -> UTC (created_at is UTC)
                    store_tz = tz(store.timezone)
                    start_local = store_tz.localize(datetime.combine(d, time.min))
                    start_utc = start_local.astimezone(timezone.utc)
                    start_naive = start_utc.replace(tzinfo=None)
                    query = query.filter(Order.created_at >= start_naive)
                else:
                    query = query.filter(Order.created_at >= datetime.combine(d, time.min))
        if to_date:
            d = self._parse_date_only(to_date)
            if d is not None:
                if store:
                    # End of day 23:59:59.999999 in store TZ -> UTC
                    store_tz = tz(store.timezone)
                    end_local = store_tz.localize(datetime.combine(d, time.max))
                    end_utc = end_local.astimezone(timezone.utc)
                    end_naive = end_utc.replace(tzinfo=None)
                    query = query.filter(Order.created_at <= end_naive)
                else:
                    query = query.filter(Order.created_at <= datetime.combine(d, time.max))

        if search and search.strip():
            s = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Order.order_number.like(s),
                    Order.customer_name.like(s),
                    Order.customer_phone.like(s),
                    Order.customer_email.like(s),
                )
            )

        if include_items:
            query = query.options(
                joinedload(Order.items).joinedload(OrderItem.options)
            )
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

        return orders, total
    
    def update_order(
        self,
        order_id: int,
        customer_name: Optional[str] = None,
        customer_phone: Optional[str] = None,
        customer_email: Optional[str] = None,
        notes: Optional[str] = None,
        discount_id: Optional[int] = None
    ) -> Order:
        """Update order information (only when status allows)."""
        order = self.get_order(order_id)
        
        # Check if order can be modified
        if order.status in ["Paid", "Completed", "Cancelled", "Done"]:
            raise BusinessRuleError(f"Cannot modify order with status: {order.status}")
        
        if customer_name is not None:
            order.customer_name = customer_name
        if customer_phone is not None:
            order.customer_phone = customer_phone
        if customer_email is not None:
            order.customer_email = customer_email
        if notes is not None:
            order.notes = notes
        
        # Apply or remove discount when discount_id is provided (None = remove, int = apply)
        if discount_id is not None:
            from domain.services.discount_service import DiscountService
            discount_service = DiscountService(self.db)
            product_ids = [i.product_id for i in order.items]
            discount = discount_service.validate_discount(discount_id, product_ids, order.store_id)
            order.discount_id = discount_id
            order.discount_amount = discount_service.calculate_discount_amount(discount, order.subtotal_amount)
            self._recalculate_order_totals(order)
        else:
            order.discount_id = None
            order.discount_amount = Decimal("0.00")
            self._recalculate_order_totals(order)
        
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def update_order_status(self, order_id: int, new_status: str) -> Order:
        """Update order status with validation."""
        order = self.get_order(order_id)
        
        valid_statuses = ["New", "Preparing", "Pending for Bill", "Paid", "Completed", "Cancelled", "Done"]
        if new_status not in valid_statuses:
            raise ValidationError(f"Invalid status. Valid statuses: {valid_statuses}")
        
        # Business rule: Can't change status from Completed/Cancelled/Done (terminal). Paid can go to Completed or Done.
        if order.status in ["Completed", "Cancelled", "Done"]:
            raise BusinessRuleError(f"Cannot change status from {order.status}")
        
        # Validate status transitions. Paid can go to Done (fully served) or Completed.
        valid_transitions = {
            "New": ["Preparing", "Pending for Bill", "Cancelled"],
            "Preparing": ["New", "Pending for Bill", "Cancelled"],
            "Pending for Bill": ["New", "Preparing", "Paid", "Cancelled"],
            "Paid": ["Completed", "Done"],
            "Completed": [],  # Terminal state
            "Cancelled": [],  # Terminal state
            "Done": [],  # Terminal state
        }
        
        allowed_next = valid_transitions.get(order.status, [])
        if new_status not in allowed_next and new_status != order.status:
            raise BusinessRuleError(f"Invalid status transition from {order.status} to {new_status}")
        
        order.status = new_status
        
        # When order status changes to "Done", update all items to "done" status
        if new_status == "Done":
            for item in order.items:
                if item.status != "done":
                    item.status = "done"
        
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def cancel_order(self, order_id: int) -> Order:
        """Cancel an order."""
        order = self.get_order(order_id)
        
        if order.status in ["Paid", "Completed", "Done"]:
            raise BusinessRuleError(f"Cannot cancel order with status: {order.status}")
        
        order.status = "Cancelled"
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def add_order_items(
        self,
        order_id: int,
        items: List[dict]
    ) -> Order:
        """Add items to an existing order."""
        order = self.get_order(order_id)
        
        # Check if order can be modified
        if order.status in ["Paid", "Completed", "Cancelled", "Done"]:
            raise BusinessRuleError(f"Cannot add items to order with status: {order.status}")
        
        # If order is "Pending for Bill", change status back to "Preparing"
        if order.status == "Pending for Bill":
            order.status = "Preparing"
        
        # Get store
        store = order.store
        
        # Validate and get products
        products_data = self._validate_and_get_products(items, store.id)
        
        # Validate product options
        for item_data, product_data in zip(items, products_data):
            if "options" in item_data:
                self._validate_product_options(
                    product_data["product"].id,
                    item_data["options"],
                    product_data["product"]
                )
        
        # Create order items
        for item_data, product_data in zip(items, products_data):
            item_calc = self._calculate_order_item(
                product_data["product"],
                item_data["quantity"],
                item_data.get("options", []),
                product_data["product_options"]
            )
            
            prod = product_data["product"]
            order_item = OrderItem(
                store_id=store.id,
                order_id=order.id,
                product_id=prod.id,
                product_name_snapshot=prod.name,
                product_description_snapshot=getattr(prod, "description", None) or None,
                unit_price=prod.base_price,
                quantity=item_data["quantity"],
                line_subtotal=item_calc["line_subtotal"],
                line_discount=Decimal("0.00"),
                line_tax=item_calc["line_tax"],
                line_total=item_calc["line_total"],
                notes=item_data.get("notes"),
                status="pending"
            )
            self.db.add(order_item)
            self.db.flush()

            # Create order item options
            if "options" in item_data:
                for option_data in item_data["options"]:
                    option_value = product_data["product_options"][option_data["option_id"]]["values"][option_data["value_id"]]
                    order_item_option = OrderItemOption(
                        store_id=store.id,
                        order_item_id=order_item.id,
                        option_name_snapshot=option_value["option_name"],
                        value_name_snapshot=option_value["value_name"],
                        price_delta=option_value["price_delta"],
                        quantity=option_data.get("quantity", 1)
                    )
                    self.db.add(order_item_option)
        
        # Recalculate order totals
        self._recalculate_order_totals(order)
        
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def remove_order_item(self, order_id: int, item_id: int) -> Order:
        """Remove an item from an order."""
        order = self.get_order(order_id)
        
        # Check if order can be modified
        if order.status in ["Paid", "Completed", "Cancelled", "Done"]:
            raise BusinessRuleError(f"Cannot remove items from order with status: {order.status}")
        
        order_item = self.db.query(OrderItem).filter(
            OrderItem.id == item_id,
            OrderItem.order_id == order_id
        ).first()
        
        if not order_item:
            raise NotFoundError("OrderItem", item_id)
        
        self.db.delete(order_item)
        
        # Recalculate order totals
        self._recalculate_order_totals(order)
        
        self.db.commit()
        self.db.refresh(order)
        return order

    def replace_order_item_options(self, order_item: OrderItem, new_options: list) -> None:
        """Replace order item options and recalc totals (§4.1.4). Modifies in place; caller commits."""
        from sqlalchemy.orm import joinedload

        order = order_item.order
        if order.status in ["Paid", "Completed", "Cancelled"]:
            raise BusinessRuleError(f"Cannot modify item in order with status: {order.status}")

        product = self.db.query(Product).filter(Product.id == order_item.product_id).options(
            joinedload(Product.options).joinedload(ProductOption.values)
        ).first()
        if not product:
            raise NotFoundError("Product", order_item.product_id)

        product_options = {}
        for opt in product.options:
            product_options[opt.id] = {
                "values": {
                    v.id: {"option_name": opt.name, "value_name": v.name, "price_delta": v.price_delta}
                    for v in opt.values if v.is_active
                }
            }

        opts = [{"option_id": o.option_id, "value_id": o.value_id, "quantity": (o.quantity if o.quantity is not None else 1)} for o in new_options]
        self._validate_product_options(product.id, opts, product)
        calc = self._calculate_order_item(product, order_item.quantity, opts, product_options)

        self.db.query(OrderItemOption).filter(OrderItemOption.order_item_id == order_item.id).delete()
        for o in opts:
            vd = product_options[o["option_id"]]["values"][o["value_id"]]
            self.db.add(OrderItemOption(
                store_id=order_item.store_id,
                order_item_id=order_item.id,
                option_name_snapshot=vd["option_name"],
                value_name_snapshot=vd["value_name"],
                price_delta=vd["price_delta"],
                quantity=o["quantity"]
            ))

        order_item.unit_price = calc["unit_price"]
        order_item.line_subtotal = calc["line_subtotal"]
        self._recalculate_order_totals(order)

    def update_item_status(
        self,
        order_id: int,
        item_id: int,
        status: str
    ) -> Order:
        """Update order item status and auto-update order status if needed."""
        order = self.get_order(order_id, include_items=True)
        order_item = next((i for i in order.items if i.id == item_id), None)
        if not order_item:
            raise NotFoundError("OrderItem", item_id)
        
        valid_statuses = ["pending", "start_making", "item_done", "ready_for_pickup", "done"]
        if status not in valid_statuses:
            raise ValidationError(f"Invalid item status: {status}. Valid statuses: {valid_statuses}")
        
        order_item.status = status
        
        # Update timestamps
        now = datetime.now(timezone.utc)
        if status == "start_making" and not order_item.started_at:
            order_item.started_at = now
        elif status == "item_done" and not order_item.completed_at:
            order_item.completed_at = now
        elif status == "ready_for_pickup" and not order_item.ready_at:
            order_item.ready_at = now
        
        # Auto-update order status (order.items already loaded, so all item statuses are current)
        self._auto_update_order_status(order)
        
        self.db.commit()
        self.db.refresh(order)
        return order
    
    @staticmethod
    def _parse_date_only(value: Optional[str]):
        """Parse YYYY-MM-DD from a string. Accepts 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM:SS' etc. Returns date or None."""
        if not value or not str(value).strip():
            return None
        s = str(value).strip()
        for part in [s, s[:10] if len(s) >= 10 else None]:
            if not part:
                continue
            try:
                return datetime.strptime(part, "%Y-%m-%d").date()
            except ValueError:
                continue
        return None

    def _validate_order_type(
        self,
        order_type: str,
        table_id: Optional[int],
        customer_email: Optional[str],
        store_id: int
    ) -> None:
        """Validate order type and required fields."""
        if order_type == "dine-in":
            if not table_id:
                raise ValidationError("table_id is required for dine-in orders")
            
            table = self.db.query(DiningTable).filter(
                DiningTable.id == table_id,
                DiningTable.store_id == store_id,
                DiningTable.is_active == True
            ).first()
            
            if not table:
                raise ValidationError("Table not found or inactive")
        
        elif order_type == "takeaway":
            if not customer_email:
                raise ValidationError("customer_email is required for takeaway orders")
            
            # Validate email format (disable DNS deliverability check for test environments)
            try:
                validate_email(customer_email, check_deliverability=False)
            except EmailNotValidError:
                raise ValidationError("Invalid email format")
            
            if table_id:
                raise ValidationError("table_id must be NULL for takeaway orders")
        
        elif order_type in ["walk-in", "pickup"]:
            # Both table_id and customer_email can be NULL for walk-in/pickup
            pass
        
        else:
            raise ValidationError(f"Invalid order type: {order_type}")
    
    def _validate_and_get_products(
        self,
        items: List[dict],
        store_id: int
    ) -> List[dict]:
        """Validate products exist and are active, return product data."""
        if not items:
            raise ValidationError("Order must have at least one item")
        
        products_data = []
        for item in items:
            product_id = item.get("product_id")
            if not product_id:
                raise ValidationError("Each item must have a product_id")
            
            product = self.db.query(Product).filter(
                Product.id == product_id,
                Product.store_id == store_id,
                Product.is_active == True
            ).first()
            
            if not product:
                raise NotFoundError("Product", product_id)
            
            # Get product options
            product_options = {}
            for option in product.options:
                option_values = {}
                for value in option.values:
                    if value.is_active:
                        option_values[value.id] = {
                            "value": value,
                            "option_name": option.name,
                            "value_name": value.name,
                            "price_delta": value.price_delta
                        }
                
                product_options[option.id] = {
                    "option": option,
                    "values": option_values
                }
            
            products_data.append({
                "product": product,
                "product_options": product_options
            })
        
        return products_data
    
    def _validate_product_options(
        self,
        product_id: int,
        selected_options: List[dict],
        product: Product
    ) -> None:
        """Validate that all required product options are selected."""
        # Get all required options for product
        required_options = [opt for opt in product.options if opt.is_required]
        
        # Build map of selected options by option_id
        selected_by_option = {}
        for selected in selected_options:
            option_id = selected.get("option_id")
            value_id = selected.get("value_id")
            if option_id not in selected_by_option:
                selected_by_option[option_id] = []
            selected_by_option[option_id].append(value_id)
        
        # Check each required option
        for required_option in required_options:
            if required_option.id not in selected_by_option:
                raise ValidationError(
                    f"Required option '{required_option.name}' must be selected for this product"
                )
            
            selected_values = selected_by_option[required_option.id]
            
            # If single selection, check exactly one value selected
            if required_option.selection_type == "single":
                if len(selected_values) != 1:
                    raise ValidationError(
                        f"Option '{required_option.name}' requires exactly one selection"
                    )
            
            # If multi selection, check min_select
            elif required_option.selection_type == "multi":
                if required_option.min_select > 0 and len(selected_values) < required_option.min_select:
                    raise ValidationError(
                        f"Option '{required_option.name}' requires at least {required_option.min_select} selections"
                    )
                
                if required_option.max_select and len(selected_values) > required_option.max_select:
                    raise ValidationError(
                        f"Option '{required_option.name}' allows at most {required_option.max_select} selections"
                    )
    
    
    def _calculate_order_item(
        self,
        product: Product,
        quantity: int,
        selected_options: List[dict],
        product_options: dict
    ) -> dict:
        """Calculate order item totals including options."""
        # Base price
        unit_price = product.base_price
        
        # Add option price deltas
        options_total_delta = Decimal("0.00")
        for option_data in selected_options:
            option_id = option_data.get("option_id")
            value_id = option_data.get("value_id")
            opt_qty = option_data.get("quantity", 1)
            
            if option_id in product_options and value_id in product_options[option_id]["values"]:
                value_data = product_options[option_id]["values"][value_id]
                # Handle both dict structure and ProductOptionValue object
                if isinstance(value_data, dict):
                    price_delta = value_data["price_delta"]
                else:
                    # It's a ProductOptionValue object
                    price_delta = value_data.price_delta
                options_total_delta += price_delta * opt_qty
        
        # Calculate final unit price with options
        final_unit_price = unit_price + options_total_delta
        
        # Calculate line subtotal
        line_subtotal = final_unit_price * quantity
        
        # Line tax will be calculated proportionally after order totals
        # For now, set to 0, will be updated in _recalculate_order_totals
        line_tax = Decimal("0.00")
        
        # Line total
        line_total = line_subtotal + line_tax
        
        return {
            "unit_price": final_unit_price,
            "line_subtotal": line_subtotal,
            "line_tax": line_tax,
            "line_total": line_total
        }
    
    def _calculate_tax(
        self,
        subtotal: Decimal,
        discount: Decimal,
        tax_rate: Decimal
    ) -> Decimal:
        """Calculate tax on subtotal after discounts."""
        if tax_rate == 0:
            return Decimal("0.00")
        
        taxable_amount = subtotal - discount
        tax = taxable_amount * tax_rate
        return round(tax, 2)  # Round to 2 decimal places
    
    def _recalculate_order_totals(self, order: Order) -> None:
        """Recalculate order totals and update item line taxes."""
        # Get store to access tax_rate
        store = self.db.query(Store).filter(Store.id == order.store_id).first()
        if not store:
            raise NotFoundError("Store", order.store_id)
        
        # Calculate subtotal from items
        subtotal = sum(item.line_subtotal for item in order.items)
        
        # Calculate tax
        tax_amount = self._calculate_tax(subtotal, order.discount_amount, store.tax_rate)
        
        # Calculate total
        total_amount = subtotal - order.discount_amount + tax_amount
        
        # Update order totals
        order.subtotal_amount = subtotal
        order.tax_amount = tax_amount
        order.total_amount = total_amount
        
        # Update item line taxes (proportional)
        if subtotal > 0:
            tax_ratio = tax_amount / subtotal
            for item in order.items:
                item.line_tax = round(item.line_subtotal * tax_ratio, 2)
                item.line_total = item.line_subtotal + item.line_tax
    
    def _auto_update_order_status(self, order: Order) -> None:
        """Auto-update order status based on item statuses.
        When all items become ready for pickup, set order to Pending for Bill
        and set every item's status to ready_for_pickup for consistency.
        """
        items = order.items
        if not items:
            return
        
        # Check if all items are ready for pickup (or done)
        all_ready = all(
            item.status in ("ready_for_pickup", "done") for item in items
        )
        
        if all_ready and order.status not in ["Paid", "Completed", "Cancelled", "Done"]:
            order.status = "Pending for Bill"
            # Ensure all items are marked ready_for_pickup when order becomes ready
            now = datetime.now(timezone.utc)
            for item in items:
                if item.status != "ready_for_pickup" and item.status != "done":
                    item.status = "ready_for_pickup"
                    if not item.ready_at:
                        item.ready_at = now
    
    def _is_store_open(self, store: Store) -> bool:
        """Check if store is currently open."""
        # Check is_open flag
        if not store.is_open:
            return False
        
        # Get current time in store timezone
        store_tz = tz(store.timezone)
        now = datetime.now(store_tz)
        day_of_week = now.weekday()  # 0=Monday, 6=Sunday
        
        # Get store hours for today
        hours = self.db.query(StoreHours).filter(
            StoreHours.store_id == store.id,
            StoreHours.day_of_week == day_of_week
        ).first()
        
        if not hours or hours.is_closed:
            return False
        
        # Check if current time is within open hours
        current_time = now.time()
        if hours.open_time and hours.close_time:
            return hours.open_time <= current_time <= hours.close_time
        
        return True
    
    def _determine_order_source(self, user: Optional[User]) -> str:
        """Determine order source based on user role."""
        if user is None:
            return "customer"
        if hasattr(user, 'roles') and user.roles:
            for role in user.roles:
                if role.name == "Customer":
                    return "customer"
            # User has roles but none is "Customer" - default to cashier
            return "cashier"
        # User has no roles - treat as customer
        return "customer"
    
    def _generate_order_number(self, store_timezone: str) -> str:
        """Generate unique order number using store's timezone."""
        import time
        store_tz = tz(store_timezone)
        max_attempts = 10
        
        for attempt in range(max_attempts):
            now = datetime.now(store_tz)
            timestamp = now.strftime("%Y-%m-%d-%H-%M-%S")
            # Use larger random range (0-999) instead of (0-99) for better uniqueness
            random_suffix = f"{random.randint(0, 999):03d}"
            order_number = f"ORD-{timestamp}-{random_suffix}"
            
            # Check for uniqueness
            existing = self.db.query(Order).filter(Order.order_number == order_number).first()
            if not existing:
                return order_number
            
            # If collision, wait a bit and retry with new timestamp
            if attempt < max_attempts - 1:
                time.sleep(0.01)  # 10ms delay to get different timestamp
        
        # Fallback: use current microsecond for extra uniqueness if still colliding
        now = datetime.now(store_tz)
        timestamp = now.strftime("%Y-%m-%d-%H-%M-%S")
        # Use microseconds (last 3 digits) for final attempt, maintaining 3-digit format
        micro_digits = f"{(now.microsecond % 1000):03d}"
        return f"ORD-{timestamp}-{micro_digits}"

