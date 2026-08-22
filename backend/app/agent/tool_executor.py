"""
Executes a tool call the LLM asked for, against the real database, and
returns a JSON-serializable result. This is the only bridge between the AI
and the database — the AI never gets direct DB access, and every tool here
delegates to the same service functions the REST API uses (so results are
guaranteed consistent with what the dashboard shows).
"""
from app.services import product_service, order_service
from app.services.order_service import OrderError


class ToolExecutionError(Exception):
    pass


def execute_tool(name, arguments, *, store_id, customer_id=None):
    arguments = arguments or {}

    if name == "search_products":
        results = product_service.search_products(
            store_id=store_id,
            query=arguments.get("query"),
            category=arguments.get("category"),
            subcategory=arguments.get("subcategory"),
            brand=arguments.get("brand"),
            color=arguments.get("color"),
            size=arguments.get("size"),
            min_price=arguments.get("min_price"),
            max_price=arguments.get("max_price"),
        )
        return {"count": len(results), "products": results}

    if name == "get_product":
        product = product_service.get_product(store_id, arguments.get("product_id"))
        if not product:
            return {"error": "Product not found."}
        return product.to_dict()

    if name == "get_categories":
        categories = product_service.get_categories(store_id)
        return {"categories": [c.to_dict() for c in categories]}

    if name == "check_inventory":
        variant = product_service.check_inventory(
            store_id, variant_id=arguments.get("variant_id"), sku=arguments.get("sku")
        )
        if not variant:
            return {"error": "Variant not found."}
        return variant.to_dict(include_product=True)

    if name == "recommend_products":
        results = product_service.recommend_products(
            store_id=store_id,
            category=arguments.get("category"),
            subcategory=arguments.get("subcategory"),
            max_price=arguments.get("max_price"),
        )
        return {"recommendations": results}

    if name == "calculate_order":
        try:
            return order_service.calculate_order(store_id, arguments.get("items") or [])
        except OrderError as e:
            return {"error": e.message, "code": e.code}

    if name == "create_order":
        try:
            order = order_service.create_order(
                store_id=store_id,
                items=arguments.get("items") or [],
                customer_id=customer_id,
                delivery_address=arguments.get("delivery_address"),
                notes=arguments.get("notes"),
                created_by_ai=True,
            )
            return {"success": True, "order": order.to_dict()}
        except OrderError as e:
            return {"success": False, "error": e.message, "code": e.code}

    if name == "get_order_status":
        order = order_service.get_order_status(store_id, order_id=arguments.get("order_id"))
        if not order:
            return {"error": "Order not found."}
        return order.to_dict()

    raise ToolExecutionError(f"Unknown tool: {name}")
