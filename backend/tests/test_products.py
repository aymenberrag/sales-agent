from app.models import Product, ProductVariant
from app.services import product_service
from app.extensions import db


def test_product_and_variant_creation(app, store):
    with app.app_context():
        product = Product(store_id=store, name="Basic Tee", brand="Urban Basics", base_price=2200)
        db.session.add(product)
        db.session.flush()

        variant = ProductVariant(
            product_id=product.id, sku="UB-BLK-M", color="Black", size="M", price=2200, stock_quantity=10
        )
        db.session.add(variant)
        db.session.commit()

        assert product.id is not None
        assert variant.id is not None
        assert variant.product_id == product.id
        assert len(product.variants) == 1


def test_search_products_by_category(app, catalog, store):
    with app.app_context():
        results = product_service.search_products(store_id=store, category="T-Shirts")
        assert len(results) == 1
        assert results[0]["name"] == "Nike Oversized T-Shirt"


def test_search_products_filters_by_color_and_size(app, catalog, store):
    with app.app_context():
        results = product_service.search_products(store_id=store, color="Black", size="L")
        assert len(results) == 1
        assert len(results[0]["variants"]) == 1
        assert results[0]["variants"][0]["color"] == "Black"


def test_search_products_no_match_for_unavailable_variant_filter(app, catalog, store):
    with app.app_context():
        results = product_service.search_products(store_id=store, color="Purple")
        assert results == []


def test_search_products_query_matches_brand(app, catalog, store):
    with app.app_context():
        results = product_service.search_products(store_id=store, query="Nike")
        assert len(results) == 1
