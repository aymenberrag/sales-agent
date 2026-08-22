from app.extensions import db
from app.models import Order, OrderItem, ProductVariant, Product, Customer, ORDER_STATUSES


class OrderError(Exception):
    """Raised for any business-rule violation (bad variant, insufficient stock, etc)."""

    def __init__(self, message, code="order_error"):
        super().__init__(message)
        self.message = message
        self.code = code


def calculate_order(store_id, items):
    """Given [{variant_id, quantity}], validate everything and return a
    priced breakdown WITHOUT persisting anything. Prices/stock always come
    from the database — never trust a client- or AI-supplied price.
    """
    if not items:
        raise OrderError("No items provided.", "empty_order")

    breakdown = []
    total = 0.0

    for raw in items:
        variant_id = raw.get("variant_id")
        quantity = raw.get("quantity", 1)

        if not variant_id or quantity is None or quantity <= 0:
            raise OrderError("Each item needs a valid variant_id and quantity > 0.", "invalid_item")

        variant = (
            ProductVariant.query.join(Product, ProductVariant.product_id == Product.id)
            .filter(Product.store_id == store_id, ProductVariant.id == variant_id)
            .first()
        )
        if not variant:
            raise OrderError(f"Variant {variant_id} not found in this store.", "variant_not_found")

        if variant.stock_quantity < quantity:
            raise OrderError(
                f"Insufficient stock for {variant.product.name} "
                f"({variant.color}/{variant.size}): requested {quantity}, "
                f"only {variant.stock_quantity} available.",
                "insufficient_stock",
            )

        unit_price = variant.price
        line_total = round(unit_price * quantity, 2)
        total += line_total

        breakdown.append(
            {
                "variant_id": variant.id,
                "product_name": variant.product.name,
                "variant": f"{variant.color or ''} / {variant.size or ''}".strip(" /"),
                "unit_price": unit_price,
                "quantity": quantity,
                "total_price": line_total,
                "available_stock": variant.stock_quantity,
            }
        )

    return {"items": breakdown, "total_amount": round(total, 2)}


def create_order(
    store_id,
    items,
    customer_id=None,
    delivery_address=None,
    notes=None,
    created_by_ai=False,
):
    """Validates + persists an order, decrements inventory, all in one
    transaction. Prices/totals are always recomputed here server-side —
    the AI (or client) never gets to set them directly.
    """
    priced = calculate_order(store_id, items)  # raises OrderError if invalid

    if customer_id:
        customer = Customer.query.filter_by(store_id=store_id, id=customer_id).first()
        if not customer:
            raise OrderError(f"Customer {customer_id} not found in this store.", "customer_not_found")

    order = Order(
        store_id=store_id,
        customer_id=customer_id,
        status="pending",
        total_amount=priced["total_amount"],
        delivery_address=delivery_address,
        notes=notes,
        created_by_ai=created_by_ai,
    )
    db.session.add(order)
    db.session.flush()  # get order.id

    for line in priced["items"]:
        variant = ProductVariant.query.get(line["variant_id"])
        # Re-check stock right before decrement (defends against races within request)
        if variant.stock_quantity < line["quantity"]:
            db.session.rollback()
            raise OrderError(
                f"Insufficient stock for {line['product_name']} at commit time.",
                "insufficient_stock",
            )
        variant.stock_quantity -= line["quantity"]

        order_item = OrderItem(
            order_id=order.id,
            variant_id=variant.id,
            product_name_snapshot=line["product_name"],
            variant_snapshot=line["variant"],
            quantity=line["quantity"],
            unit_price=line["unit_price"],
            total_price=line["total_price"],
        )
        db.session.add(order_item)

    db.session.commit()
    return order


def update_order_status(store_id, order_id, new_status):
    if new_status not in ORDER_STATUSES:
        raise OrderError(f"Invalid status '{new_status}'.", "invalid_status")

    order = Order.query.filter_by(store_id=store_id, id=order_id).first()
    if not order:
        raise OrderError(f"Order {order_id} not found.", "order_not_found")

    order.status = new_status
    db.session.commit()
    return order


def get_order_status(store_id, order_id=None, customer_id=None):
    q = Order.query.filter_by(store_id=store_id)
    if order_id:
        return q.filter_by(id=order_id).first()
    if customer_id:
        return q.filter_by(customer_id=customer_id).order_by(Order.created_at.desc()).first()
    return None
