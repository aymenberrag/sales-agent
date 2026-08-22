from datetime import datetime, timezone

from app.extensions import db


class Store(db.Model):
    __tablename__ = "stores"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=True)
    store_type = db.Column(db.String(40), nullable=False, default="clothing")
    currency = db.Column(db.String(10), nullable=False, default="DZD")
    logo = db.Column(db.String(300), nullable=True)

    # Contact info (used by Settings page)
    contact_phone = db.Column(db.String(40), nullable=True)
    contact_email = db.Column(db.String(160), nullable=True)
    contact_address = db.Column(db.String(300), nullable=True)

    # AI settings
    ai_enabled = db.Column(db.Boolean, default=True)
    agent_name = db.Column(db.String(80), default="AI Sales Agent")
    welcome_message = db.Column(
        db.Text, default="Hi! Welcome to our store. How can I help you today?"
    )
    sales_instructions = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    users = db.relationship("User", back_populates="store")
    categories = db.relationship(
        "Category", back_populates="store", cascade="all, delete-orphan"
    )
    products = db.relationship(
        "Product", back_populates="store", cascade="all, delete-orphan"
    )
    customers = db.relationship(
        "Customer", back_populates="store", cascade="all, delete-orphan"
    )
    orders = db.relationship(
        "Order", back_populates="store", cascade="all, delete-orphan"
    )
    sales = db.relationship("Sale", back_populates="store", cascade="all, delete-orphan")
    conversations = db.relationship(
        "Conversation", back_populates="store", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "store_type": self.store_type,
            "currency": self.currency,
            "logo": self.logo,
            "contact_phone": self.contact_phone,
            "contact_email": self.contact_email,
            "contact_address": self.contact_address,
            "ai_enabled": self.ai_enabled,
            "agent_name": self.agent_name,
            "welcome_message": self.welcome_message,
            "sales_instructions": self.sales_instructions,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
