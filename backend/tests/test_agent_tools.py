from app.agent.tool_executor import execute_tool, ToolExecutionError
import pytest


def test_search_products_tool(app, catalog, store):
    with app.app_context():
        result = execute_tool("search_products", {"category": "T-Shirts"}, store_id=store)
        assert result["count"] == 1
        assert result["products"][0]["name"] == "Nike Oversized T-Shirt"


def test_get_product_tool(app, catalog, store):
    with app.app_context():
        result = execute_tool("get_product", {"product_id": catalog["product_id"]}, store_id=store)
        assert result["name"] == "Nike Oversized T-Shirt"
        assert len(result["variants"]) == 2


def test_get_product_tool_not_found(app, catalog, store):
    with app.app_context():
        result = execute_tool("get_product", {"product_id": 9999}, store_id=store)
        assert "error" in result


def test_get_categories_tool(app, catalog, store):
    with app.app_context():
        result = execute_tool("get_categories", {}, store_id=store)
        assert len(result["categories"]) == 1
        assert result["categories"][0]["name"] == "T-Shirts"
        assert result["categories"][0]["subcategories"][0]["name"] == "Oversized"


def test_check_inventory_tool(app, catalog, store):
    with app.app_context():
        result = execute_tool(
            "check_inventory", {"variant_id": catalog["in_stock_variant_id"]}, store_id=store
        )
        assert result["stock_quantity"] == 7
        assert result["in_stock"] is True


def test_calculate_order_tool_never_trusts_ai_price(app, catalog, store):
    """Even if the AI supplied a 'price' field, the tool must ignore it and
    always use the real database price."""
    with app.app_context():
        result = execute_tool(
            "calculate_order",
            {"items": [{"variant_id": catalog["in_stock_variant_id"], "quantity": 1, "price": 1}]},
            store_id=store,
        )
        assert result["total_amount"] == 4500.0  # not 1


def test_calculate_order_tool_insufficient_stock_returns_error_not_exception(app, catalog, store):
    with app.app_context():
        result = execute_tool(
            "calculate_order",
            {"items": [{"variant_id": catalog["out_of_stock_variant_id"], "quantity": 1}]},
            store_id=store,
        )
        assert result["code"] == "insufficient_stock"


def test_create_order_tool_creates_real_order(app, catalog, store, customer):
    with app.app_context():
        result = execute_tool(
            "create_order",
            {"items": [{"variant_id": catalog["in_stock_variant_id"], "quantity": 2}]},
            store_id=store,
            customer_id=customer,
        )
        assert result["success"] is True
        assert result["order"]["total_amount"] == 9000.0
        assert result["order"]["created_by_ai"] is True


def test_create_order_tool_fails_gracefully_on_bad_variant(app, catalog, store, customer):
    with app.app_context():
        result = execute_tool(
            "create_order",
            {"items": [{"variant_id": 88888, "quantity": 1}]},
            store_id=store,
            customer_id=customer,
        )
        assert result["success"] is False
        assert result["code"] == "variant_not_found"


def test_unknown_tool_raises(app, store):
    with app.app_context():
        with pytest.raises(ToolExecutionError):
            execute_tool("not_a_real_tool", {}, store_id=store)
