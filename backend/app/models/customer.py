from datetime import datetime, timezone

from app.extensions import db


class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"), nullable=False)

    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=True)
    email = db.Column(db.String(160), nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    store = db.relationship("Store", back_populates="customers")
    orders = db.relationship("Order", back_populates="customer")
    conversations = db.relationship("Conversation", back_populates="customer")

    def to_dict(self, include_stats=False):
        data = {
            "id": self.id,
            "store_id": self.store_id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_stats:
            orders = self.orders
            data["order_count"] = len(orders)
            data["total_spent"] = sum(
                o.total_amount for o in orders if o.status != "cancelled"
            )
            last_order = max(orders, key=lambda o: o.created_at) if orders else None
            data["last_order_at"] = (
                last_order.created_at.isoformat() if last_order else None
            )
        return data
