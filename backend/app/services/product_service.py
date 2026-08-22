from app.extensions import db
from app.models import Product, ProductVariant, Category, Subcategory


def search_products(
    store_id,
    query=None,
    category=None,
    subcategory=None,
    brand=None,
    color=None,
    size=None,
    min_price=None,
    max_price=None,
    limit=20,
):
    """Search products+variants with flexible filters.

    Category/subcategory are matched by name (case-insensitive), since
    that's how both the owner UI and the AI naturally refer to them.
    Returns a list of product dicts, each with only the variants that
    matched color/size/price filters (if any were given).
    """
    q = Product.query.filter(Product.store_id == store_id)

    if category:
        q = q.join(Category, Product.category_id == Category.id, isouter=True).filter(
            db.func.lower(Category.name) == category.strip().lower()
        )
    if subcategory:
        q = q.join(
            Subcategory, Product.subcategory_id == Subcategory.id, isouter=True
        ).filter(db.func.lower(Subcategory.name) == subcategory.strip().lower())
    if brand:
        q = q.filter(Product.brand.ilike(f"%{brand}%"))
    if query:
        like = f"%{query}%"
        q = q.filter(
            db.or_(
                Product.name.ilike(like),
                Product.description.ilike(like),
                Product.brand.ilike(like),
            )
        )

    products = q.order_by(Product.name).limit(limit).all()

    results = []
    for p in products:
        variants = p.variants
        if color:
            variants = [v for v in variants if v.color and v.color.lower() == color.strip().lower()]
        if size:
            variants = [v for v in variants if v.size and v.size.lower() == size.strip().lower()]
        if min_price is not None:
            variants = [v for v in variants if v.price >= min_price]
        if max_price is not None:
            variants = [v for v in variants if v.price <= max_price]

        # If variant-level filters were given and nothing matched, skip product.
        if (color or size or min_price is not None or max_price is not None) and not variants:
            continue

        data = p.to_dict(include_variants=False)
        data["variants"] = [v.to_dict() for v in variants]
        results.append(data)

    return results


def get_product(store_id, product_id):
    return Product.query.filter_by(store_id=store_id, id=product_id).first()


def get_categories(store_id):
    return Category.query.filter_by(store_id=store_id).order_by(Category.name).all()


def check_inventory(store_id, variant_id=None, sku=None):
    """Return stock info for a specific variant, scoped to the store."""
    q = ProductVariant.query.join(Product, ProductVariant.product_id == Product.id).filter(
        Product.store_id == store_id
    )
    if variant_id:
        q = q.filter(ProductVariant.id == variant_id)
    elif sku:
        q = q.filter(ProductVariant.sku == sku)
    else:
        return None
    return q.first()


def recommend_products(store_id, category=None, subcategory=None, max_price=None, limit=5):
    """Simple ranking: filter by category/price, prefer items with stock,
    then cheaper items first (reasonable default for recommendations)."""
    q = Product.query.filter(Product.store_id == store_id)
    if category:
        q = q.join(Category, Product.category_id == Category.id, isouter=True).filter(
            db.func.lower(Category.name) == category.strip().lower()
        )
    if subcategory:
        q = q.join(
            Subcategory, Product.subcategory_id == Subcategory.id, isouter=True
        ).filter(db.func.lower(Subcategory.name) == subcategory.strip().lower())

    products = q.all()

    def score(p):
        in_stock = any(v.stock_quantity > 0 for v in p.variants)
        cheapest = min((v.price for v in p.variants), default=p.base_price)
        return (0 if in_stock else 1, cheapest)

    if max_price is not None:
        products = [
            p for p in products if any(v.price <= max_price for v in p.variants) or p.base_price <= max_price
        ]

    products = sorted(products, key=score)[:limit]
    return [p.to_dict() for p in products]
