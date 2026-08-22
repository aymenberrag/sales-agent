from datetime import datetime, timezone

from app.extensions import db


class ProductVariant(db.Model):
    __tablename__ = "product_variants"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)

    sku = db.Column(db.String(80), unique=True, nullable=False)
    color = db.Column(db.String(60), nullable=True)
    size = db.Column(db.String(20), nullable=True)
    price = db.Column(db.Float, nullable=False, default=0)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    product = db.relationship("Product", back_populates="variants")
    order_items = db.relationship("OrderItem", back_populates="variant")

    __table_args__ = (
        db.CheckConstraint("stock_quantity >= 0", name="ck_variant_stock_nonneg"),
    )

    def to_dict(self, include_product=False):
        data = {
            "id": self.id,
            "product_id": self.product_id,
            "sku": self.sku,
            "color": self.color,
            "size": self.size,
            "price": self.price,
            "stock_quantity": self.stock_quantity,
            "in_stock": self.stock_quantity > 0,
        }
        if include_product and self.product:
            data["product_name"] = self.product.name
            data["brand"] = self.product.brand
            data["image_url"] = self.product.image_url
        return data
