import pytest

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import Store, Category, Subcategory, Product, ProductVariant, Customer


@pytest.fixture()
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def store(app):
    with app.app_context():
        s = Store(name="Test Store", store_type="clothing", currency="DZD")
        db.session.add(s)
        db.session.commit()
        return s.id


@pytest.fixture()
def catalog(app, store):
    """Creates one category/subcategory/product with two variants
    (one in stock, one out of stock)."""
    with app.app_context():
        cat = Category(store_id=store, name="T-Shirts")
        db.session.add(cat)
        db.session.flush()
        sub = Subcategory(category_id=cat.id, name="Oversized")
        db.session.add(sub)
        db.session.flush()

        product = Product(
            store_id=store,
            category_id=cat.id,
            subcategory_id=sub.id,
            name="Nike Oversized T-Shirt",
            brand="Nike",
            base_price=4500,
        )
        db.session.add(product)
        db.session.flush()

        in_stock = ProductVariant(
            product_id=product.id, sku="NIK-BLK-L", color="Black", size="L", price=4500, stock_quantity=7
        )
        out_of_stock = ProductVariant(
            product_id=product.id, sku="NIK-WHT-L", color="White", size="L", price=4500, stock_quantity=0
        )
        db.session.add_all([in_stock, out_of_stock])
        db.session.commit()

        return {
            "product_id": product.id,
            "in_stock_variant_id": in_stock.id,
            "out_of_stock_variant_id": out_of_stock.id,
        }


@pytest.fixture()
def customer(app, store):
    with app.app_context():
        c = Customer(store_id=store, name="Test Customer", phone="+213555000000")
        db.session.add(c)
        db.session.commit()
        return c.id
