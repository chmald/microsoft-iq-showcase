"""Helpers shared by the live smoke test and the live app: settings, Azure Developer CLI sign-in, MCP sessions and answer judging.

Everything here runs inside the sample's own locked Python environment (it needs mcp, httpx and azure-identity, imported
only when a call is made) and signs in with the Azure Developer CLI for the target tenant, never with the ambient az login.
"""
from __future__ import annotations

import asyncio
import re
import sys
import time

SEARCH_SCOPE = "https://search.azure.com/.default"
FABRIC_SCOPE = "https://api.fabric.microsoft.com/.default"
OPENAI_SCOPE = "https://cognitiveservices.azure.com/.default"
KB_API_VERSION = "2026-05-01-preview"

_settings: dict[str, str] = {}
_tokens: dict[str, tuple[str, float]] = {}


def load_settings(env_file) -> None:
    """Read the sample's generated .env file; process environment variables fill any gaps."""
    from dotenv import dotenv_values

    _settings.clear()
    _settings.update({key: value for key, value in dotenv_values(env_file).items() if value})


def setting(name: str, default: str = "") -> str:
    import os

    return _settings.get(name) or os.environ.get(name, default)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def excerpt(text: str, needles: list[str], width: int = 220) -> str:
    """Return a short single-line window around the first needle that occurs in the text."""
    flat = re.sub(r"\s+", " ", text).strip()
    for needle in needles:
        at = flat.lower().find(needle.lower())
        if at >= 0:
            start = max(0, at - width // 3)
            return ("..." if start else "") + flat[start : start + width] + ("..." if start + width < len(flat) else "")
    return flat[:width] + ("..." if len(flat) > width else "")


def evaluate(text: str, expect: dict) -> tuple[str, str]:
    """Judge a response against expectAll (every substring), expectAny (one substring) and expectRegex (one pattern)."""
    flat = normalize(text)
    if not flat.strip():
        return "FAIL", "the response was empty"
    problems = []
    missing = [token for token in expect.get("expectAll", []) if normalize(token) not in flat]
    if missing:
        problems.append("missing: " + ", ".join(missing))
    any_tokens = expect.get("expectAny", [])
    if any_tokens and not any(normalize(token) in flat for token in any_tokens):
        problems.append("none of: " + ", ".join(any_tokens))
    patterns = expect.get("expectRegex", [])
    if patterns and not any(re.search(pattern, flat) for pattern in patterns):
        problems.append("no pattern matched: " + ", ".join(patterns))
    if problems:
        return "FAIL", "; ".join(problems)
    matched = expect.get("expectAll", []) or expect.get("expectAny", []) or ["pattern"]
    return "PASS", "found " + ", ".join(matched[:8]) + (" ..." if len(matched) > 8 else "")


def result_text(result) -> str:
    return "\n".join(block.text for block in result.content if getattr(block, "type", "") == "text")


def retrieve_arguments(tool, queries: list[str]) -> dict:
    """Build the arguments for a knowledge-base retrieve tool from its advertised input schema."""
    properties = (getattr(tool, "inputSchema", None) or {}).get("properties", {})
    if "queries" in properties:
        return {"queries": queries}
    for name in ("query", "request"):
        if name in properties:
            return {name: queries[0]}
    return {"queries": queries}


def agent_tool(tools: list):
    """The data agent's tool. The sample publishes one, named DataAgent_ followed by the agent's name."""
    return next((tool for tool in tools if tool.name.startswith("DataAgent_")), tools[0] if tools else None)


def data_agent_arguments(tool, question: str) -> dict:
    """Build the arguments for the data agent's tool from its advertised input schema; the sample passes userQuestion."""
    properties = (getattr(tool, "inputSchema", None) or {}).get("properties", {})
    for name in ("userQuestion", "question", "query", "request"):
        if name in properties:
            return {name: question}
    return {"userQuestion": question}


def azd_token(scope: str) -> str:
    """A token for the scope from the Azure Developer CLI sign-in, reused until it is about to expire (each lookup runs azd)."""
    cached = _tokens.get(scope)
    if cached and cached[1] - time.time() > 300:
        return cached[0]
    from azure.identity import AzureDeveloperCliCredential

    token = AzureDeveloperCliCredential(tenant_id=setting("AZURE_TENANT_ID")).get_token(scope)
    _tokens[scope] = (token.token, float(token.expires_on))
    return token.token


def open_session(url: str, scope: str, *, redirects: bool):
    """Open an authenticated MCP session over streamable HTTP, signed in through azd for the target tenant."""
    from contextlib import asynccontextmanager

    import httpx
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    @asynccontextmanager
    async def manager():
        async with httpx.AsyncClient(
            headers={"Authorization": f"Bearer {azd_token(scope)}"},
            follow_redirects=redirects,
            timeout=httpx.Timeout(30, read=300),
        ) as http_client:
            async with streamable_http_client(url, http_client=http_client) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    yield session

    return manager()


async def with_retries(operation, attempts: int = 2, delay: float = 8.0):
    for attempt in range(1, attempts + 1):
        try:
            return await operation()
        except Exception as error:  # noqa: BLE001 - surface the last error after the final attempt
            if attempt == attempts:
                raise
            print(f"    retrying after {type(error).__name__}: {str(error)[:120]}", file=sys.stderr)
            await asyncio.sleep(delay)
