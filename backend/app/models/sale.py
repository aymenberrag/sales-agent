from datetime import datetime, timezone

from app.extensions import db


class Sale(db.Model):
    __tablename__ = "sales"

    id = db.Column(db.Integer, primary_key=True)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"), nullable=False)
    order_id = db.Column(
        db.Integer, db.ForeignKey("orders.id"), nullable=False, unique=True
    )
    total_amount = db.Column(db.Float, nullable=False, default=0)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    store = db.relationship("Store", back_populates="sales")
    order = db.relationship("Order", back_populates="sale")

    def to_dict(self):
        return {
            "id": self.id,
            "store_id": self.store_id,
            "order_id": self.order_id,
            "total_amount": self.total_amount,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
