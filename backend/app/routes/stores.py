from flask import Blueprint, request, jsonify, g

from app.extensions import db
from app.models import Store
from app.services.auth_service import login_required

stores_bp = Blueprint("stores", __name__)


@stores_bp.get("")
@login_required
def get_store():
    store = Store.query.get(g.store_id)
    if not store:
        return jsonify({"error": "Store not found."}), 404
    return jsonify(store.to_dict())


@stores_bp.put("")
@login_required
def update_store():
    store = Store.query.get(g.store_id)
    if not store:
        return jsonify({"error": "Store not found."}), 404

    data = request.get_json(silent=True) or {}
    editable_fields = [
        "name",
        "description",
        "currency",
        "logo",
        "contact_phone",
        "contact_email",
        "contact_address",
        "ai_enabled",
        "agent_name",
        "welcome_message",
        "sales_instructions",
    ]
    for field in editable_fields:
        if field in data:
            setattr(store, field, data[field])

    db.session.commit()
    return jsonify(store.to_dict())
