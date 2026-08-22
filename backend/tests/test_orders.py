import pytest

from app.services import product_service, order_service
from app.services.order_service import OrderError
from app.models import ProductVariant


def test_check_inventory_by_variant_id(app, catalog, store):
    with app.app_context():
        variant = product_service.check_inventory(store, variant_id=catalog["in_stock_variant_id"])
        assert variant is not None
        assert variant.stock_quantity == 7


def test_check_inventory_by_sku(app, catalog, store):
    with app.app_context():
        variant = product_service.check_inventory(store, sku="NIK-BLK-L")
        assert variant is not None
        assert variant.color == "Black"


def test_calculate_order_uses_db_prices_not_client_supplied(app, catalog, store):
    with app.app_context():
        result = order_service.calculate_order(
            store, [{"variant_id": catalog["in_stock_variant_id"], "quantity": 2}]
        )
        assert result["total_amount"] == 9000.0
        assert result["items"][0]["unit_price"] == 4500.0


def test_calculate_order_raises_on_insufficient_stock(app, catalog, store):
    with app.app_context():
        with pytest.raises(OrderError) as exc_info:
            order_service.calculate_order(
                store, [{"variant_id": catalog["out_of_stock_variant_id"], "quantity": 1}]
            )
        assert exc_info.value.code == "insufficient_stock"


def test_calculate_order_raises_on_unknown_variant(app, catalog, store):
    with app.app_context():
        with pytest.raises(OrderError) as exc_info:
            order_service.calculate_order(store, [{"variant_id": 99999, "quantity": 1}])
        assert exc_info.value.code == "variant_not_found"


def test_create_order_decreases_inventory(app, catalog, store, customer):
    with app.app_context():
        variant_id = catalog["in_stock_variant_id"]
        order = order_service.create_order(
            store_id=store,
            items=[{"variant_id": variant_id, "quantity": 2}],
            customer_id=customer,
            created_by_ai=True,
        )
        assert order.id is not None
        assert order.status == "pending"
        assert order.total_amount == 9000.0
        assert order.created_by_ai is True

        variant = ProductVariant.query.get(variant_id)
        assert variant.stock_quantity == 5  # 7 - 2


def test_create_order_fails_and_does_not_decrement_on_insufficient_stock(app, catalog, store, customer):
    with app.app_context():
        variant_id = catalog["out_of_stock_variant_id"]
        with pytest.raises(OrderError):
            order_service.create_order(
                store_id=store,
                items=[{"variant_id": variant_id, "quantity": 3}],
                customer_id=customer,
            )
        variant = ProductVariant.query.get(variant_id)
        assert variant.stock_quantity == 0  # unchanged


def test_create_order_rejects_unknown_customer(app, catalog, store):
    with app.app_context():
        with pytest.raises(OrderError) as exc_info:
            order_service.create_order(
                store_id=store,
                items=[{"variant_id": catalog["in_stock_variant_id"], "quantity": 1}],
                customer_id=99999,
            )
        assert exc_info.value.code == "customer_not_found"


def test_update_order_status_and_invalid_status(app, catalog, store, customer):
    with app.app_context():
        order = order_service.create_order(
            store_id=store,
            items=[{"variant_id": catalog["in_stock_variant_id"], "quantity": 1}],
            customer_id=customer,
        )
        updated = order_service.update_order_status(store, order.id, "confirmed")
        assert updated.status == "confirmed"

        with pytest.raises(OrderError) as exc_info:
            order_service.update_order_status(store, order.id, "not_a_real_status")
        assert exc_info.value.code == "invalid_status"
