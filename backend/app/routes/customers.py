from flask import Blueprint, request, jsonify, g

from app.extensions import db
from app.models import Customer, Conversation
from app.services.auth_service import login_required

customers_bp = Blueprint("customers", __name__)


@customers_bp.get("")
@login_required
def list_customers():
    customers = Customer.query.filter_by(store_id=g.store_id).order_by(Customer.name).all()
    return jsonify([c.to_dict(include_stats=True) for c in customers])


@customers_bp.get("/<int:customer_id>")
@login_required
def get_customer(customer_id):
    customer = Customer.query.filter_by(store_id=g.store_id, id=customer_id).first()
    if not customer:
        return jsonify({"error": "Customer not found."}), 404

    data = customer.to_dict(include_stats=True)
    data["orders"] = [o.to_dict(include_items=False) for o in customer.orders]
    conversations = (
        Conversation.query.filter_by(store_id=g.store_id, customer_id=customer_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    data["conversations"] = [c.to_dict() for c in conversations]
    return jsonify(data)


@customers_bp.post("")
@login_required
def create_customer():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required."}), 400

    customer = Customer(
        store_id=g.store_id,
        name=name,
        phone=data.get("phone"),
        email=data.get("email"),
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify(customer.to_dict()), 201


@customers_bp.put("/<int:customer_id>")
@login_required
def update_customer(customer_id):
    customer = Customer.query.filter_by(store_id=g.store_id, id=customer_id).first()
    if not customer:
        return jsonify({"error": "Customer not found."}), 404

    data = request.get_json(silent=True) or {}
    for field in ["name", "phone", "email"]:
        if field in data:
            setattr(customer, field, data[field])
    db.session.commit()
    return jsonify(customer.to_dict())
