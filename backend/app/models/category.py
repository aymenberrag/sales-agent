from datetime import datetime, timezone

from app.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    store_id = db.Column(db.Integer, db.ForeignKey("stores.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    store = db.relationship("Store", back_populates="categories")
    subcategories = db.relationship(
        "Subcategory", back_populates="category", cascade="all, delete-orphan"
    )
    products = db.relationship("Product", back_populates="category")

    def to_dict(self, include_subcategories=True):
        data = {
            "id": self.id,
            "store_id": self.store_id,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_subcategories:
            data["subcategories"] = [s.to_dict() for s in self.subcategories]
        return data
