from flask import Blueprint, request, jsonify, g

from app.models import Order
from app.services.auth_service import login_required
from app.services import order_service
from app.services.order_service import OrderError
from app.services.sales_service import record_sale_if_delivered

orders_bp = Blueprint("orders", __name__)


@orders_bp.get("")
@login_required
def list_orders():
    q = Order.query.filter_by(store_id=g.store_id)
    status = request.args.get("status")
    if status:
        q = q.filter_by(status=status)
    orders = q.order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


@orders_bp.get("/<int:order_id>")
@login_required
def get_order(order_id):
    order = Order.query.filter_by(store_id=g.store_id, id=order_id).first()
    if not order:
        return jsonify({"error": "Order not found."}), 404
    return jsonify(order.to_dict())


@orders_bp.post("")
@login_required
def create_order_route():
    """Manual order creation by the store owner (e.g. phone order)."""
    data = request.get_json(silent=True) or {}
    try:
        order = order_service.create_order(
            store_id=g.store_id,
            items=data.get("items") or [],
            customer_id=data.get("customer_id"),
            delivery_address=data.get("delivery_address"),
            notes=data.get("notes"),
            created_by_ai=False,
        )
        return jsonify(order.to_dict()), 201
    except OrderError as e:
        return jsonify({"error": e.message, "code": e.code}), 400


@orders_bp.patch("/<int:order_id>/status")
@login_required
def update_status(order_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    try:
        order = order_service.update_order_status(g.store_id, order_id, new_status)
        record_sale_if_delivered(order)
        return jsonify(order.to_dict())
    except OrderError as e:
        return jsonify({"error": e.message, "code": e.code}), 400
