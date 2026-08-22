"""
AI provider abstraction.

AIService defines the interface the agent talks to. OpenRouterService is the
concrete implementation used for this prototype. Swapping providers later
means writing a new *Service class and changing get_ai_service() — nothing
in app/agent/ needs to change.

The frontend NEVER sees this module or any API key; it only ever calls
POST /api/agent/chat on our own backend.
"""
import json
from abc import ABC, abstractmethod

import requests

from flask import current_app


class AIServiceError(Exception):
    pass


class AIService(ABC):
    @abstractmethod
    def chat(self, messages, tools=None, tool_choice="auto"):
        """Send a chat completion request.

        messages: list of {role, content} (OpenAI-style), may also include
                  tool_call/tool_result-shaped messages.
        tools: OpenAI-style tool/function definitions, or None.

        Returns a normalized dict:
        {
            "content": str | None,
            "tool_calls": [{"id": str, "name": str, "arguments": dict}, ...],
        }
        """
        raise NotImplementedError


class OpenRouterService(AIService):
    def __init__(self, api_key=None, model=None, base_url=None):
        self.api_key = api_key or current_app.config.get("OPENROUTER_API_KEY")
        self.model = model or current_app.config.get("AI_MODEL")
        self.base_url = base_url or current_app.config.get("OPENROUTER_BASE_URL")

        if not self.api_key:
            raise AIServiceError(
                "OPENROUTER_API_KEY is not configured. Set it in backend/.env."
            )
        if not self.model:
            raise AIServiceError(
                "AI_MODEL is not configured. Set it in backend/.env (e.g. "
                "'openai/gpt-4o-mini' or any OpenRouter model id)."
            )

    def chat(self, messages, tools=None, tool_choice="auto"):
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            # Optional but recommended by OpenRouter for attribution:
            "HTTP-Referer": "https://sales-agent.local",
            "X-Title": "AI Store Manager - Sales Agent",
        }
        payload = {
            "model": self.model,
            "messages": messages,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = tool_choice

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=60)
        except requests.RequestException as e:
            raise AIServiceError(f"Failed to reach OpenRouter: {e}") from e

        if resp.status_code != 200:
            raise AIServiceError(
                f"OpenRouter returned {resp.status_code}: {resp.text[:500]}"
            )

        data = resp.json()
        try:
            choice = data["choices"][0]["message"]
        except (KeyError, IndexError) as e:
            raise AIServiceError(f"Unexpected OpenRouter response shape: {data}") from e

        tool_calls = []
        for tc in choice.get("tool_calls") or []:
            fn = tc.get("function", {})
            raw_args = fn.get("arguments") or "{}"
            try:
                args = json.loads(raw_args)
            except (TypeError, ValueError):
                args = {}
            tool_calls.append({"id": tc.get("id"), "name": fn.get("name"), "arguments": args})

        return {"content": choice.get("content"), "tool_calls": tool_calls}


def get_ai_service():
    """Factory: picks the concrete AIService based on AI_PROVIDER env var."""
    provider = (current_app.config.get("AI_PROVIDER") or "openrouter").lower()
    if provider == "openrouter":
        return OpenRouterService()
    raise AIServiceError(f"Unsupported AI_PROVIDER: {provider}")
