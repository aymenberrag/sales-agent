from datetime import datetime, timedelta, timezone

from sqlalchemy import func

from app.extensions import db
from app.models import (
    Sale,
    Order,
    OrderItem,
    Product,
    ProductVariant,
    Category,
    Conversation,
    Message,
)


def record_sale_if_delivered(order):
    """Call this whenever an order's status changes. Creates a Sale exactly
    once when (and only when) the order becomes 'delivered'. Not every order
    is a sale — only ones the business marks as completed."""
    if order.status != "delivered":
        return None
    if order.sale is not None:
        return order.sale

    sale = Sale(store_id=order.store_id, order_id=order.id, total_amount=order.total_amount)
    db.session.add(sale)
    db.session.commit()
    return sale


def _day_start(dt):
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def dashboard_stats(store_id):
    now = datetime.now(timezone.utc)
    today_start = _day_start(now)

    today_sales_total = (
        db.session.query(func.coalesce(func.sum(Sale.total_amount), 0))
        .filter(Sale.store_id == store_id, Sale.created_at >= today_start)
        .scalar()
    )

    total_orders = Order.query.filter_by(store_id=store_id).count()
    pending_orders = Order.query.filter_by(store_id=store_id, status="pending").count()
    product_count = Product.query.filter_by(store_id=store_id).count()
    customer_count = (
        db.session.query(func.count(func.distinct(Order.customer_id)))
        .filter(Order.store_id == store_id, Order.customer_id.isnot(None))
        .scalar()
    )

    low_stock = (
        db.session.query(ProductVariant, Product)
        .join(Product, ProductVariant.product_id == Product.id)
        .filter(Product.store_id == store_id, ProductVariant.stock_quantity <= 5)
        .order_by(ProductVariant.stock_quantity.asc())
        .limit(10)
        .all()
    )
    low_stock_products = [
        {
            "variant_id": v.id,
            "product_name": p.name,
            "color": v.color,
            "size": v.size,
            "stock_quantity": v.stock_quantity,
        }
        for v, p in low_stock
    ]

    recent_orders = (
        Order.query.filter_by(store_id=store_id)
        .order_by(Order.created_at.desc())
        .limit(5)
        .all()
    )

    top_products_rows = (
        db.session.query(
            OrderItem.product_name_snapshot,
            func.sum(OrderItem.quantity).label("units_sold"),
            func.sum(OrderItem.total_price).label("revenue"),
        )
        .join(Order, OrderItem.order_id == Order.id)
        .filter(Order.store_id == store_id, Order.status != "cancelled")
        .group_by(OrderItem.product_name_snapshot)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        .all()
    )
    top_products = [
        {"name": r[0], "units_sold": int(r[1] or 0), "revenue": float(r[2] or 0)}
        for r in top_products_rows
    ]

    recent_conversations = (
        Conversation.query.filter_by(store_id=store_id)
        .order_by(Conversation.updated_at.desc())
        .limit(5)
        .all()
    )

    # Sales over last 7 days for the chart
    sales_last_7_days = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        next_day = day + timedelta(days=1)
        total = (
            db.session.query(func.coalesce(func.sum(Sale.total_amount), 0))
            .filter(Sale.store_id == store_id, Sale.created_at >= day, Sale.created_at < next_day)
            .scalar()
        )
        sales_last_7_days.append({"date": day.strftime("%Y-%m-%d"), "total": float(total or 0)})

    return {
        "today_sales": float(today_sales_total or 0),
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "products": product_count,
        "customers": customer_count,
        "low_stock_products": low_stock_products,
        "recent_orders": [o.to_dict(include_items=False) for o in recent_orders],
        "top_products": top_products,
        "recent_conversations": [c.to_dict() for c in recent_conversations],
        "sales_last_7_days": sales_last_7_days,
    }


def analytics_stats(store_id):
    orders = Order.query.filter_by(store_id=store_id).filter(Order.status != "cancelled").all()
    order_ids = [o.id for o in orders]

    revenue = sum(o.total_amount for o in orders)
    order_count = len(orders)
    units_sold = (
        db.session.query(func.coalesce(func.sum(OrderItem.quantity), 0))
        .filter(OrderItem.order_id.in_(order_ids or [-1]))
        .scalar()
    )
    avg_order_value = (revenue / order_count) if order_count else 0

    top_products_rows = (
        db.session.query(
            OrderItem.product_name_snapshot,
            func.sum(OrderItem.quantity).label("units_sold"),
            func.sum(OrderItem.total_price).label("revenue"),
        )
        .filter(OrderItem.order_id.in_(order_ids or [-1]))
        .group_by(OrderItem.product_name_snapshot)
        .order_by(func.sum(OrderItem.total_price).desc())
        .limit(10)
        .all()
    )
    top_products = [
        {"name": r[0], "units_sold": int(r[1] or 0), "revenue": float(r[2] or 0)}
        for r in top_products_rows
    ]

    top_categories_rows = (
        db.session.query(Category.name, func.sum(OrderItem.total_price).label("revenue"))
        .join(ProductVariant, OrderItem.variant_id == ProductVariant.id)
        .join(Product, ProductVariant.product_id == Product.id)
        .join(Category, Product.category_id == Category.id)
        .filter(OrderItem.order_id.in_(order_ids or [-1]))
        .group_by(Category.name)
        .order_by(func.sum(OrderItem.total_price).desc())
        .all()
    )
    top_categories = [{"name": r[0], "revenue": float(r[1] or 0)} for r in top_categories_rows]

    # Sales over time (last 30 days)
    now = datetime.now(timezone.utc)
    today_start = _day_start(now)
    sales_over_time = []
    for i in range(29, -1, -1):
        day = today_start - timedelta(days=i)
        next_day = day + timedelta(days=1)
        total = (
            db.session.query(func.coalesce(func.sum(Sale.total_amount), 0))
            .filter(Sale.store_id == store_id, Sale.created_at >= day, Sale.created_at < next_day)
            .scalar()
        )
        sales_over_time.append({"date": day.strftime("%Y-%m-%d"), "total": float(total or 0)})

    # AI metrics
    ai_conversations = Conversation.query.filter_by(store_id=store_id).count()
    ai_orders = Order.query.filter_by(store_id=store_id, created_by_ai=True).count()

    return {
        "revenue": float(revenue),
        "orders": order_count,
        "units_sold": int(units_sold or 0),
        "avg_order_value": round(avg_order_value, 2),
        "top_products": top_products,
        "top_categories": top_categories,
        "sales_over_time": sales_over_time,
        "ai_conversations": ai_conversations,
        "ai_created_orders": ai_orders,
    }
