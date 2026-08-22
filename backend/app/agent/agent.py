"""
The agent loop:

customer message -> load context -> LLM (+ tool schemas)
  -> if LLM asks for tool(s): execute against real DB -> feed results back to LLM
  -> repeat until LLM returns a plain text answer
  -> persist everything -> return to caller

This is intentionally provider-agnostic: it only talks to AIService's
normalized chat() interface, so swapping OpenRouter for another provider
later doesn't touch this file.
"""
import json

from app.extensions import db
from app.models import Store, Conversation, Message
from app.agent.tools import TOOL_DEFINITIONS
from app.agent.tool_executor import execute_tool
from app.agent.prompts import build_system_prompt
from app.services.ai_service import get_ai_service, AIServiceError

MAX_TOOL_ITERATIONS = 6


class AgentError(Exception):
    pass


def _get_or_create_conversation(store_id, conversation_id, customer_id):
    if conversation_id:
        conv = Conversation.query.filter_by(store_id=store_id, id=conversation_id).first()
        if conv:
            return conv
    conv = Conversation(store_id=store_id, customer_id=customer_id)
    db.session.add(conv)
    db.session.commit()
    return conv


def handle_customer_message(store_id, conversation_id, customer_message, customer_id=None):
    store = Store.query.get(store_id)
    if not store:
        raise AgentError("Store not found.")
    if not store.ai_enabled:
        raise AgentError("The AI agent is disabled for this store.")

    conversation = _get_or_create_conversation(store_id, conversation_id, customer_id)

    # Persist the incoming customer message first.
    user_msg = Message(conversation_id=conversation.id, role="user", content=customer_message)
    db.session.add(user_msg)
    db.session.commit()

    # Build the message list: system prompt + prior history + new message.
    history = (
        Message.query.filter_by(conversation_id=conversation.id)
        .order_by(Message.created_at)
        .all()
    )
    messages = [{"role": "system", "content": build_system_prompt(store)}]
    for m in history:
        if m.role in ("user", "assistant"):
            messages.append({"role": m.role, "content": m.content})

    try:
        ai = get_ai_service()
    except AIServiceError as e:
        raise AgentError(str(e)) from e

    tools_used = []

    for _ in range(MAX_TOOL_ITERATIONS):
        try:
            result = ai.chat(messages, tools=TOOL_DEFINITIONS)
        except AIServiceError as e:
            raise AgentError(str(e)) from e

        tool_calls = result.get("tool_calls") or []

        if not tool_calls:
            final_text = result.get("content") or ""
            assistant_msg = Message(
                conversation_id=conversation.id, role="assistant", content=final_text
            )
            assistant_msg.set_tools_used(tools_used)
            db.session.add(assistant_msg)
            conversation.updated_at = assistant_msg.created_at
            db.session.commit()
            return {
                "conversation_id": conversation.id,
                "reply": final_text,
                "tools_used": tools_used,
            }

        # Model wants to call tool(s). Append its tool-call message, then
        # execute each tool against the real DB and append results.
        assistant_tool_msg = {
            "role": "assistant",
            "content": result.get("content") or None,
            "tool_calls": [
                {
                    "id": tc["id"],
                    "type": "function",
                    "function": {
                        "name": tc["name"],
                        "arguments": json.dumps(tc["arguments"]),
                    },
                }
                for tc in tool_calls
            ],
        }
        messages.append(assistant_tool_msg)

        for tc in tool_calls:
            tools_used.append(tc["name"])
            try:
                tool_result = execute_tool(
                    tc["name"], tc["arguments"], store_id=store_id, customer_id=customer_id
                )
            except Exception as e:  # tool executor raised — surface to model, not customer
                tool_result = {"error": f"Tool execution failed: {e}"}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": json.dumps(tool_result, default=str),
                }
            )

    # Safety valve: too many tool iterations without a final answer.
    fallback = (
        "Sorry, I'm having trouble completing that request right now. "
        "Could you rephrase, or ask about something more specific?"
    )
    assistant_msg = Message(conversation_id=conversation.id, role="assistant", content=fallback)
    assistant_msg.set_tools_used(tools_used)
    db.session.add(assistant_msg)
    db.session.commit()
    return {"conversation_id": conversation.id, "reply": fallback, "tools_used": tools_used}
