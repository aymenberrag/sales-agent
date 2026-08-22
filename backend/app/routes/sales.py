from flask import Blueprint, jsonify, g

from app.models import Sale
from app.services.auth_service import login_required

sales_bp = Blueprint("sales", __name__)


@sales_bp.get("")
@login_required
def list_sales():
    sales = Sale.query.filter_by(store_id=g.store_id).order_by(Sale.created_at.desc()).all()
    return jsonify([s.to_dict() for s in sales])
