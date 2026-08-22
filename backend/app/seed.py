"""
Seed script: creates a demo clothing store "Urban Style DZ" with a realistic
catalog, customers, and orders. Run with:

    cd backend && . venv/bin/activate && python -m app.seed
"""
from app import create_app
from app.extensions import db
from app.models import (
    Store,
    User,
    Category,
    Subcategory,
    Product,
    ProductVariant,
    Customer,
    Order,
    OrderItem,
    Sale,
    Conversation,
    Message,
)

CATEGORY_TREE = {
    "T-Shirts": ["Oversized", "Regular Fit", "Polo"],
    "Pants": ["Jeans", "Cargo", "Chinos"],
    "Hoodies": ["Pullover", "Zip-Up"],
    "Shoes": ["Sneakers", "Running", "Casual"],
    "Jackets": ["Bomber", "Denim"],
}

# name, category, subcategory, brand, base_price, image_url, [ (color, size, price_delta, stock) ]
PRODUCTS = [
    (
        "Nike Oversized T-Shirt", "T-Shirts", "Oversized", "Nike", 4500,
        "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600",
        [
            ("Black", "S", 0, 4), ("Black", "M", 0, 5), ("Black", "L", 0, 7),
            ("Black", "XL", 0, 2), ("White", "M", 0, 3), ("White", "L", 0, 0),
        ],
    ),
    (
        "Adidas Regular T-Shirt", "T-Shirts", "Regular Fit", "Adidas", 3800,
        "https://images.unsplash.com/photo-1503341504253-dff4815485f1?w=600",
        [("Black", "M", 0, 6), ("Black", "L", 0, 8), ("Navy", "M", 0, 4), ("Navy", "L", 0, 5)],
    ),
    (
        "Basic Cotton T-Shirt", "T-Shirts", "Regular Fit", "Urban Basics", 2200,
        "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600",
        [
            ("White", "S", 0, 10), ("White", "M", 0, 12), ("White", "L", 0, 9),
            ("Grey", "M", 0, 7), ("Grey", "L", 0, 6),
        ],
    ),
    (
        "Graphic Street T-Shirt", "T-Shirts", "Polo", "Urban Basics", 3200,
        "https://images.unsplash.com/photo-1503341504253-dff4815485f1?w=600",
        [("Black", "M", 0, 5), ("Black", "L", 0, 3), ("White", "L", 0, 4)],
    ),
    (
        "Nike Cargo Pants", "Pants", "Cargo", "Nike", 7800,
        "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=600",
        [("Khaki", "M", 0, 5), ("Khaki", "L", 0, 6), ("Black", "M", 0, 3), ("Black", "L", 0, 4)],
    ),
    (
        "Classic Blue Jeans", "Pants", "Jeans", "Urban Basics", 6500,
        "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=600",
        [("Blue", "30", 0, 6), ("Blue", "32", 0, 8), ("Blue", "34", 0, 5), ("Blue", "36", 0, 2)],
    ),
    (
        "Premium Black Hoodie", "Hoodies", "Pullover", "Urban Basics", 6900,
        "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=600",
        [
            ("Black", "S", 0, 5), ("Black", "M", 0, 9), ("Black", "L", 0, 7),
            ("Black", "XL", 0, 3), ("Grey", "M", 0, 4),
        ],
    ),
    (
        "Adidas Running Shoes", "Shoes", "Running", "Adidas", 12500,
        "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600",
        [("White", "41", 0, 4), ("White", "42", 0, 6), ("Black", "42", 0, 3), ("Black", "43", 0, 5)],
    ),
    (
        "Urban Bomber Jacket", "Jackets", "Bomber", "Urban Basics", 9800,
        "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600",
        [("Black", "M", 0, 3), ("Black", "L", 0, 4), ("Olive", "L", 0, 2)],
    ),
]

CUSTOMERS = [
    ("Amine Bensalem", "+213555010101", "amine.b@example.com"),
    ("Yasmine Kaci", "+213555020202", "yasmine.k@example.com"),
    ("Sofiane Hamdi", "+213555030303", "sofiane.h@example.com"),
]


def slugify_sku(brand, name, color, size):
    parts = [
        (brand or "GEN")[:3].upper(),
        "".join(w[0] for w in name.split()[:2]).upper(),
        (color or "NA")[:3].upper(),
        (size or "NA").upper(),
    ]
    return "-".join(parts)


def run():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        store = Store(
            name="Urban Style DZ",
            description="Modern streetwear for Algeria's youth.",
            store_type="clothing",
            currency="DZD",
            contact_phone="+213555000000",
            contact_email="hello@urbanstyledz.com",
            contact_address="Algiers, Algeria",
            ai_enabled=True,
            agent_name="Sarah",
            welcome_message="Hi! Welcome to Urban Style DZ 👋 How can I help you today?",
            sales_instructions=(
                "Be friendly and concise. Prices are in DZD. We ship across Algeria."
            ),
        )
        db.session.add(store)
        db.session.flush()

        owner = User(name="Store Owner", email="owner@urbanstyledz.com", store_id=store.id)
        owner.set_password("password123")
        db.session.add(owner)

        # Categories / subcategories
        category_objs = {}
        subcategory_objs = {}
        for cat_name, subs in CATEGORY_TREE.items():
            cat = Category(store_id=store.id, name=cat_name)
            db.session.add(cat)
            db.session.flush()
            category_objs[cat_name] = cat
            for sub_name in subs:
                sub = Subcategory(category_id=cat.id, name=sub_name)
                db.session.add(sub)
                db.session.flush()
                subcategory_objs[(cat_name, sub_name)] = sub

        # Products + variants
        product_objs = []
        for name, cat_name, sub_name, brand, base_price, image_url, variants in PRODUCTS:
            product = Product(
                store_id=store.id,
                category_id=category_objs[cat_name].id,
                subcategory_id=subcategory_objs[(cat_name, sub_name)].id,
                name=name,
                description=f"{brand} {name} — quality streetwear from Urban Style DZ.",
                brand=brand,
                base_price=base_price,
                image_url=image_url,
            )
            db.session.add(product)
            db.session.flush()
            product_objs.append(product)

            for color, size, price_delta, stock in variants:
                variant = ProductVariant(
                    product_id=product.id,
                    sku=slugify_sku(brand, name, color, size),
                    color=color,
                    size=size,
                    price=base_price + price_delta,
                    stock_quantity=stock,
                )
                db.session.add(variant)

        db.session.flush()

        # Customers
        customer_objs = []
        for name, phone, email in CUSTOMERS:
            c = Customer(store_id=store.id, name=name, phone=phone, email=email)
            db.session.add(c)
            db.session.flush()
            customer_objs.append(c)

        db.session.commit()

        # Demo orders: pull real variants so prices/stock are consistent.
        nike_tshirt = product_objs[0]
        black_l = next(v for v in nike_tshirt.variants if v.color == "Black" and v.size == "L")
        hoodie = product_objs[6]
        hoodie_black_m = next(v for v in hoodie.variants if v.color == "Black" and v.size == "M")
        jeans = product_objs[5]
        jeans_32 = next(v for v in jeans.variants if v.size == "32")

        def make_order(customer, items, status, created_by_ai=False, address=None):
            total = 0
            order = Order(
                store_id=store.id,
                customer_id=customer.id,
                status=status,
                total_amount=0,
                delivery_address=address or "Algiers, Algeria",
                created_by_ai=created_by_ai,
            )
            db.session.add(order)
            db.session.flush()
            for variant, qty in items:
                line_total = variant.price * qty
                total += line_total
                db.session.add(
                    OrderItem(
                        order_id=order.id,
                        variant_id=variant.id,
                        product_name_snapshot=variant.product.name,
                        variant_snapshot=f"{variant.color} / {variant.size}",
                        quantity=qty,
                        unit_price=variant.price,
                        total_price=line_total,
                    )
                )
            order.total_amount = total
            db.session.commit()
            return order

        order1 = make_order(customer_objs[0], [(black_l, 2)], "delivered", created_by_ai=True)
        db.session.add(Sale(store_id=store.id, order_id=order1.id, total_amount=order1.total_amount))
        db.session.commit()

        order2 = make_order(customer_objs[1], [(hoodie_black_m, 1), (jeans_32, 1)], "shipped")
        order3 = make_order(customer_objs[2], [(black_l, 1)], "pending", created_by_ai=True)

        # Demo AI conversation
        conv = Conversation(store_id=store.id, customer_id=customer_objs[0].id)
        db.session.add(conv)
        db.session.flush()
        db.session.add_all(
            [
                Message(conversation_id=conv.id, role="user", content="What oversized T-shirts do you have?"),
                Message(
                    conversation_id=conv.id,
                    role="assistant",
                    content="We have the Nike Oversized T-Shirt in Black (S–XL) and White (M, L). Want details on a specific size or color?",
                ),
                Message(conversation_id=conv.id, role="user", content="Do you have the black one in L?"),
                Message(
                    conversation_id=conv.id,
                    role="assistant",
                    content="Yes! Black, size L is in stock — 4,500 DZD. Would you like to order it?",
                ),
            ]
        )
        db.session.commit()

        print("Seed complete.")
        print(f"Store: {store.name} (id={store.id})")
        print(f"Owner login: owner@urbanstyledz.com / password123")
        print(f"Products: {Product.query.count()}, Variants: {ProductVariant.query.count()}")
        print(f"Customers: {Customer.query.count()}, Orders: {Order.query.count()}, Sales: {Sale.query.count()}")


if __name__ == "__main__":
    run()
