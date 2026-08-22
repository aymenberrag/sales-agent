from flask import Blueprint, request, jsonify, g

from app.extensions import db
from app.models import Category, Subcategory
from app.services.auth_service import login_required

categories_bp = Blueprint("categories", __name__)


@categories_bp.get("")
@login_required
def list_categories():
    categories = Category.query.filter_by(store_id=g.store_id).order_by(Category.name).all()
    return jsonify([c.to_dict() for c in categories])


@categories_bp.post("")
@login_required
def create_category():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required."}), 400

    category = Category(store_id=g.store_id, name=name)
    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201


@categories_bp.put("/<int:category_id>")
@login_required
def update_category(category_id):
    category = Category.query.filter_by(store_id=g.store_id, id=category_id).first()
    if not category:
        return jsonify({"error": "Category not found."}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data:
        category.name = data["name"].strip()
    db.session.commit()
    return jsonify(category.to_dict())


@categories_bp.delete("/<int:category_id>")
@login_required
def delete_category(category_id):
    category = Category.query.filter_by(store_id=g.store_id, id=category_id).first()
    if not category:
        return jsonify({"error": "Category not found."}), 404

    db.session.delete(category)
    db.session.commit()
    return jsonify({"success": True})


@categories_bp.post("/<int:category_id>/subcategories")
@login_required
def create_subcategory(category_id):
    category = Category.query.filter_by(store_id=g.store_id, id=category_id).first()
    if not category:
        return jsonify({"error": "Category not found."}), 404

    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required."}), 400

    subcategory = Subcategory(category_id=category.id, name=name)
    db.session.add(subcategory)
    db.session.commit()
    return jsonify(subcategory.to_dict()), 201


@categories_bp.put("/subcategories/<int:subcategory_id>")
@login_required
def update_subcategory(subcategory_id):
    subcategory = (
        Subcategory.query.join(Category, Subcategory.category_id == Category.id)
        .filter(Category.store_id == g.store_id, Subcategory.id == subcategory_id)
        .first()
    )
    if not subcategory:
        return jsonify({"error": "Subcategory not found."}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data:
        subcategory.name = data["name"].strip()
    db.session.commit()
    return jsonify(subcategory.to_dict())


@categories_bp.delete("/subcategories/<int:subcategory_id>")
@login_required
def delete_subcategory(subcategory_id):
    subcategory = (
        Subcategory.query.join(Category, Subcategory.category_id == Category.id)
        .filter(Category.store_id == g.store_id, Subcategory.id == subcategory_id)
        .first()
    )
    if not subcategory:
        return jsonify({"error": "Subcategory not found."}), 404

    db.session.delete(subcategory)
    db.session.commit()
    return jsonify({"success": True})
