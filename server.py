"""Grok MCP Server — exposes xAI Grok API tools to Claude Code."""

import json
import os
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from pydantic import Field

load_dotenv(Path(__file__).parent / ".env")

XAI_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-3-latest"

mcp = FastMCP("grok")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_api_key() -> str:
    key = os.environ.get("XAI_API_KEY")
    if not key:
        raise ValueError(
            "XAI_API_KEY environment variable is not set. "
            "Get your key at https://console.x.ai"
        )
    return key


async def _xai_request(endpoint: str, payload: dict) -> dict:
    """Make an authenticated POST request to the xAI API."""
    api_key = _get_api_key()
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(
            f"{XAI_BASE_URL}{endpoint}",
            json=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        resp.raise_for_status()
        return resp.json()


def _parse_responses_output(data: dict) -> str:
    """Extract text and citations from the Responses API output."""
    parts: list[str] = []
    for item in data.get("output", []):
        if item.get("type") == "message":
            for content in item.get("content", []):
                text = content.get("text", "")
                if text:
                    parts.append(text)
                annotations = content.get("annotations", [])
                if annotations:
                    citations = []
                    for ann in annotations:
                        if ann.get("type") == "url_citation":
                            title = ann.get("title", "")
                            url = ann.get("url", "")
                            citations.append(f"- [{title}]({url})")
                    if citations:
                        parts.append("\n**Sources:**\n" + "\n".join(citations))
    return "\n\n".join(parts) if parts else json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@mcp.tool()
async def grok_x_search(
    query: str = Field(description="Search query for X/Twitter"),
    from_date: Optional[str] = Field(
        default=None,
        description="Start date in YYYY-MM-DD format",
    ),
    to_date: Optional[str] = Field(
        default=None,
        description="End date in YYYY-MM-DD format",
    ),
    allowed_x_handles: Optional[list[str]] = Field(
        default=None,
        description="Only include posts from these X handles (max 10)",
    ),
    excluded_x_handles: Optional[list[str]] = Field(
        default=None,
        description="Exclude posts from these X handles (max 10)",
    ),
    enable_image_understanding: Optional[bool] = Field(
        default=None,
        description="Enable image analysis in posts",
    ),
) -> str:
    """Search X/Twitter posts in real-time via Grok. Returns posts with citations."""
    tool_config: dict = {"type": "x_search"}
    if from_date:
        tool_config["from_date"] = from_date
    if to_date:
        tool_config["to_date"] = to_date
    if allowed_x_handles:
        tool_config["allowed_x_handles"] = allowed_x_handles
    if excluded_x_handles:
        tool_config["excluded_x_handles"] = excluded_x_handles
    if enable_image_understanding is not None:
        tool_config["enable_image_understanding"] = enable_image_understanding

    payload = {
        "model": DEFAULT_MODEL,
        "input": [{"role": "user", "content": query}],
        "tools": [tool_config],
    }
    data = await _xai_request("/responses", payload)
    return _parse_responses_output(data)


@mcp.tool()
async def grok_web_search(
    query: str = Field(description="Web search query"),
    allowed_domains: Optional[list[str]] = Field(
        default=None,
        description="Restrict search to these domains (max 5)",
    ),
    excluded_domains: Optional[list[str]] = Field(
        default=None,
        description="Exclude these domains from results (max 5)",
    ),
) -> str:
    """Search the web via Grok. Returns information with source citations."""
    tool_config: dict = {"type": "web_search"}
    filters = {}
    if allowed_domains:
        filters["allowed_domains"] = allowed_domains
    if excluded_domains:
        filters["excluded_domains"] = excluded_domains
    if filters:
        tool_config["filters"] = filters

    payload = {
        "model": DEFAULT_MODEL,
        "input": [{"role": "user", "content": query}],
        "tools": [tool_config],
    }
    data = await _xai_request("/responses", payload)
    return _parse_responses_output(data)


@mcp.tool()
async def grok_chat(
    message: str = Field(description="Message to send to Grok"),
    system_prompt: Optional[str] = Field(
        default=None,
        description="Optional system prompt to set Grok's behavior",
    ),
    model: Optional[str] = Field(
        default=None,
        description="Model to use (default: grok-3-latest)",
    ),
) -> str:
    """Chat with Grok directly. Use for second opinions or cross-checking."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": message})

    payload = {
        "model": model or DEFAULT_MODEL,
        "messages": messages,
    }
    data = await _xai_request("/chat/completions", payload)
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        return json.dumps(data, indent=2)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
