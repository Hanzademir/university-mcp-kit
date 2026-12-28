"""Universal Local LLM Agent Harness for university-mcp-kit (Ollama, LM Studio, llama.cpp, vLLM)."""

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import Callable
from typing import Any

import httpx

DEFAULT_LOCAL_BASE_URL = "http://127.0.0.1:11434/v1"
DEFAULT_LOCAL_MODEL = "qwen2.5:7b"


def build_openai_tool_schemas(mcp_server: Any) -> list[dict[str, Any]]:
    """Export all registered FastMCP tools as OpenAI-compatible JSON function schemas."""
    tools = asyncio.run(mcp_server.list_tools())
    schemas: list[dict[str, Any]] = []
    for t in tools:
        params = (
            t.inputSchema
            if isinstance(t.inputSchema, dict)
            else {"type": "object", "properties": {}}
        )
        schemas.append(
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": (t.description or "").strip()[:1024],
                    "parameters": params,
                },
            }
        )
    return schemas


def execute_mcp_tool(
    mcp_server: Any,
    tool_name: str,
    arguments: dict[str, Any],
    *,
    write_tools: frozenset[str] = frozenset(),
    confirm_callback: Callable[[str, dict[str, Any]], bool] | None = None,
) -> dict[str, Any]:
    """Execute a FastMCP tool with code-enforced human confirmation on write tools."""
    args = dict(arguments or {})
    if tool_name in write_tools and args.get("confirm") is True:
        approved = confirm_callback(tool_name, args) if confirm_callback else False
        if not approved:
            return {
                "blocked_by_harness": True,
                "tool": tool_name,
                "reason": "Write tool blocked: explicit human confirmation is required.",
            }

    async def _call() -> Any:
        res = await mcp_server.call_tool(tool_name, args)
        if isinstance(res, tuple) and len(res) == 2:
            return res[1] if res[1] is not None else [getattr(b, "text", str(b)) for b in res[0]]
        if isinstance(res, list):
            texts = [getattr(b, "text", str(b)) for b in res]
            if len(texts) == 1:
                try:
                    return json.loads(texts[0])
                except json.JSONDecodeError:
                    return {"text": texts[0]}
            return {"results": texts}
        return res

    try:
        out = asyncio.run(_call())
        return out if isinstance(out, dict) else {"result": out}
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


class LocalLLMHarness:
    """OpenAI-compatible tool-calling loop for Ollama, LM Studio, llama.cpp, and vLLM."""

    def __init__(
        self,
        mcp_server: Any,
        *,
        base_url: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        max_tool_rounds: int = 8,
        write_tools: frozenset[str] = frozenset(),
        confirm_callback: Callable[[str, dict[str, Any]], bool] | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.mcp_server = mcp_server
        self.base_url = (
            base_url or os.environ.get("UNI_MCP_LLM_BASE_URL") or DEFAULT_LOCAL_BASE_URL
        ).rstrip("/")
        self.model = model or os.environ.get("UNI_MCP_LLM_MODEL") or DEFAULT_LOCAL_MODEL
        self.api_key = api_key or os.environ.get("UNI_MCP_LLM_API_KEY") or "local-no-key"
        self.max_tool_rounds = max(1, min(max_tool_rounds, 15))
        self.write_tools = write_tools
        self.confirm_callback = confirm_callback
        self._http = http_client or httpx.Client(timeout=120.0)
        self._owns_http = http_client is None
        self.tools = build_openai_tool_schemas(mcp_server)
        self.messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": getattr(mcp_server, "instructions", "")
                or "You are a helpful university campus assistant.",
            }
        ]

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def ask(self, user_prompt: str) -> str:
        self.messages.append({"role": "user", "content": user_prompt})
        endpoint = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        for _ in range(self.max_tool_rounds):
            resp = self._http.post(
                endpoint,
                headers=headers,
                json={
                    "model": self.model,
                    "messages": self.messages,
                    "tools": self.tools,
                    "tool_choice": "auto",
                },
            )
            resp.raise_for_status()
            choice = resp.json()["choices"][0]["message"]
            tool_calls = choice.get("tool_calls") or []
            if not tool_calls:
                answer = str(choice.get("content") or "").strip()
                self.messages.append({"role": "assistant", "content": answer})
                return answer

            self.messages.append(
                {
                    "role": "assistant",
                    "content": choice.get("content") or "",
                    "tool_calls": tool_calls,
                }
            )
            for tc in tool_calls:
                fn = tc.get("function") or {}
                name = str(fn.get("name") or "")
                raw_args = fn.get("arguments") or "{}"
                if isinstance(raw_args, str):
                    try:
                        parsed_args = json.loads(raw_args)
                    except json.JSONDecodeError:
                        parsed_args = {}
                elif isinstance(raw_args, dict):
                    parsed_args = raw_args
                else:
                    parsed_args = {}

                out = execute_mcp_tool(
                    self.mcp_server,
                    name,
                    parsed_args,
                    write_tools=self.write_tools,
                    confirm_callback=self.confirm_callback,
                )
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": str(tc.get("id") or name),
                        "name": name,
                        "content": json.dumps(out, ensure_ascii=False)[:16000],
                    }
                )
        return "Reached maximum tool-calling rounds."
