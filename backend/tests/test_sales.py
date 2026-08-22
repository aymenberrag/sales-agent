from app.models import Sale
from app.services import order_service
from app.services.sales_service import record_sale_if_delivered


def test_sale_created_only_on_delivered(app, catalog, store, customer):
    with app.app_context():
        order = order_service.create_order(
            store_id=store,
            items=[{"variant_id": catalog["in_stock_variant_id"], "quantity": 1}],
            customer_id=customer,
        )

        # Not delivered yet -> no sale
        sale = record_sale_if_delivered(order)
        assert sale is None
        assert Sale.query.filter_by(order_id=order.id).first() is None

        order_service.update_order_status(store, order.id, "confirmed")
        sale = record_sale_if_delivered(order)
        assert sale is None

        order_service.update_order_status(store, order.id, "delivered")
        sale = record_sale_if_delivered(order)
        assert sale is not None
        assert sale.total_amount == order.total_amount

        # Calling again shouldn't create a duplicate sale
        sale_again = record_sale_if_delivered(order)
        assert sale_again.id == sale.id
        assert Sale.query.filter_by(order_id=order.id).count() == 1
