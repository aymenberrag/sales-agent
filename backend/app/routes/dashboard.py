from flask import Blueprint, jsonify, g

from app.services.auth_service import login_required
from app.services.sales_service import dashboard_stats, analytics_stats

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("")
@login_required
def get_dashboard():
    return jsonify(dashboard_stats(g.store_id))


@dashboard_bp.get("/analytics")
@login_required
def get_analytics():
    return jsonify(analytics_stats(g.store_id))
