from flask import Blueprint, request, jsonify, g

from app.models import Conversation, Customer
from app.services.auth_service import login_required
from app.agent.agent import handle_customer_message, AgentError

agent_bp = Blueprint("agent", __name__)


@agent_bp.post("/chat")
@login_required
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    conversation_id = data.get("conversation_id")
    customer_id = data.get("customer_id")

    if not message:
        return jsonify({"error": "message is required."}), 400

    if customer_id:
        customer = Customer.query.filter_by(store_id=g.store_id, id=customer_id).first()
        if not customer:
            return jsonify({"error": "Customer not found."}), 404

    try:
        result = handle_customer_message(
            store_id=g.store_id,
            conversation_id=conversation_id,
            customer_message=message,
            customer_id=customer_id,
        )
        return jsonify(result)
    except AgentError as e:
        return jsonify({"error": str(e)}), 400


conversations_bp = Blueprint("conversations", __name__)


@conversations_bp.get("")
@login_required
def list_conversations():
    conversations = (
        Conversation.query.filter_by(store_id=g.store_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    return jsonify([c.to_dict() for c in conversations])


@conversations_bp.get("/<int:conversation_id>")
@login_required
def get_conversation(conversation_id):
    conversation = Conversation.query.filter_by(store_id=g.store_id, id=conversation_id).first()
    if not conversation:
        return jsonify({"error": "Conversation not found."}), 404
    return jsonify(conversation.to_dict(include_messages=True))
