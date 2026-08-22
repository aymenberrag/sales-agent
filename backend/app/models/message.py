import json
from datetime import datetime, timezone

from app.extensions import db

MESSAGE_ROLES = ["user", "assistant", "tool", "system"]


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id"), nullable=False
    )

    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)

    # JSON-encoded list of tool names used to produce this message (assistant only).
    # Powers the "AI used: search_products, check_inventory" debug UI.
    tools_used = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    conversation = db.relationship("Conversation", back_populates="messages")

    def set_tools_used(self, tool_names):
        self.tools_used = json.dumps(tool_names or [])

    def get_tools_used(self):
        if not self.tools_used:
            return []
        try:
            return json.loads(self.tools_used)
        except (TypeError, ValueError):
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "role": self.role,
            "content": self.content,
            "tools_used": self.get_tools_used(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
