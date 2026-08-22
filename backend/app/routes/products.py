from flask import Blueprint, request, jsonify, g

from app.extensions import db
from app.models import Product, ProductVariant, Category, Subcategory
from app.services.auth_service import login_required
from app.services import product_service

products_bp = Blueprint("products", __name__)


@products_bp.get("")
@login_required
def list_products():
    q = Product.query.filter_by(store_id=g.store_id)

    category_id = request.args.get("category_id", type=int)
    subcategory_id = request.args.get("subcategory_id", type=int)
    search = request.args.get("search")

    if category_id:
        q = q.filter(Product.category_id == category_id)
    if subcategory_id:
        q = q.filter(Product.subcategory_id == subcategory_id)
    if search:
        like = f"%{search}%"
        q = q.filter(db.or_(Product.name.ilike(like), Product.brand.ilike(like)))

    products = q.order_by(Product.name).all()
    return jsonify([p.to_dict() for p in products])


@products_bp.get("/<int:product_id>")
@login_required
def get_product(product_id):
    product = Product.query.filter_by(store_id=g.store_id, id=product_id).first()
    if not product:
        return jsonify({"error": "Product not found."}), 404
    return jsonify(product.to_dict())


@products_bp.post("")
@login_required
def create_product():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name is required."}), 400

    product = Product(
        store_id=g.store_id,
        category_id=data.get("category_id"),
        subcategory_id=data.get("subcategory_id"),
        name=name,
        description=data.get("description"),
        brand=data.get("brand"),
        base_price=data.get("base_price", 0),
        image_url=data.get("image_url"),
    )
    db.session.add(product)
    db.session.flush()

    for v in data.get("variants") or []:
        if not v.get("sku"):
            return jsonify({"error": "Each variant requires a sku."}), 400
        variant = ProductVariant(
            product_id=product.id,
            sku=v["sku"],
            color=v.get("color"),
            size=v.get("size"),
            price=v.get("price", product.base_price),
            stock_quantity=v.get("stock_quantity", 0),
        )
        db.session.add(variant)

    db.session.commit()
    return jsonify(product.to_dict()), 201


@products_bp.put("/<int:product_id>")
@login_required
def update_product(product_id):
    product = Product.query.filter_by(store_id=g.store_id, id=product_id).first()
    if not product:
        return jsonify({"error": "Product not found."}), 404

    data = request.get_json(silent=True) or {}
    editable = ["name", "description", "brand", "base_price", "image_url", "category_id", "subcategory_id"]
    for field in editable:
        if field in data:
            setattr(product, field, data[field])

    db.session.commit()
    return jsonify(product.to_dict())


@products_bp.delete("/<int:product_id>")
@login_required
def delete_product(product_id):
    product = Product.query.filter_by(store_id=g.store_id, id=product_id).first()
    if not product:
        return jsonify({"error": "Product not found."}), 404

    db.session.delete(product)
    db.session.commit()
    return jsonify({"success": True})


# --- Variants ---

@products_bp.post("/<int:product_id>/variants")
@login_required
def add_variant(product_id):
    product = Product.query.filter_by(store_id=g.store_id, id=product_id).first()
    if not product:
        return jsonify({"error": "Product not found."}), 404

    data = request.get_json(silent=True) or {}
    if not data.get("sku"):
        return jsonify({"error": "sku is required."}), 400
    if ProductVariant.query.filter_by(sku=data["sku"]).first():
        return jsonify({"error": "SKU already exists."}), 409

    variant = ProductVariant(
        product_id=product.id,
        sku=data["sku"],
        color=data.get("color"),
        size=data.get("size"),
        price=data.get("price", product.base_price),
        stock_quantity=data.get("stock_quantity", 0),
    )
    db.session.add(variant)
    db.session.commit()
    return jsonify(variant.to_dict()), 201


@products_bp.put("/variants/<int:variant_id>")
@login_required
def update_variant(variant_id):
    variant = (
        ProductVariant.query.join(Product, ProductVariant.product_id == Product.id)
        .filter(Product.store_id == g.store_id, ProductVariant.id == variant_id)
        .first()
    )
    if not variant:
        return jsonify({"error": "Variant not found."}), 404

    data = request.get_json(silent=True) or {}
    for field in ["color", "size", "price", "stock_quantity", "sku"]:
        if field in data:
            setattr(variant, field, data[field])

    if variant.stock_quantity < 0:
        return jsonify({"error": "Stock cannot be negative."}), 400

    db.session.commit()
    return jsonify(variant.to_dict())


@products_bp.delete("/variants/<int:variant_id>")
@login_required
def delete_variant(variant_id):
    variant = (
        ProductVariant.query.join(Product, ProductVariant.product_id == Product.id)
        .filter(Product.store_id == g.store_id, ProductVariant.id == variant_id)
        .first()
    )
    if not variant:
        return jsonify({"error": "Variant not found."}), 404

    db.session.delete(variant)
    db.session.commit()
    return jsonify({"success": True})


@products_bp.get("/search")
@login_required
def search():
    results = product_service.search_products(
        store_id=g.store_id,
        query=request.args.get("query"),
        category=request.args.get("category"),
        subcategory=request.args.get("subcategory"),
        brand=request.args.get("brand"),
        color=request.args.get("color"),
        size=request.args.get("size"),
        min_price=request.args.get("min_price", type=float),
        max_price=request.args.get("max_price", type=float),
    )
    return jsonify(results)
