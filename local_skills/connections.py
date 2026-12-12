"""Project-scoped MCP configuration; credentials and approvals stay with clients."""
import json
from pathlib import Path
import re

TOOLS = ("graphify", "context7", "linear", "playwright", "mobbin")
REMOTE_URLS = {"context7": "https://mcp.context7.com/mcp", "linear": "https://mcp.linear.app/mcp",
               "mobbin": "https://api.mobbin.com/mcp"}
PLAYWRIGHT_PACKAGE = "@playwright/mcp@0.0.86"


def configuration(client: str, tools: list[str], workspace: Path | None = None) -> tuple[Path, bytes]:
    unknown = set(tools) - set(TOOLS)
    if unknown:
        raise ValueError(f"Unknown tools: {', '.join(sorted(unknown))}")
    servers = {}
    for name in sorted(set(tools)):
        if name == "graphify":
            if workspace is None:
                raise ValueError("Graphify configuration requires the target workspace.")
            from .graphify_runtime import executable, graph_path
            servers[name] = {"command": str(executable("graphify-mcp")),
                             "args": ["--graph", str(graph_path(workspace))],
                             "env": {"GRAPHIFY_BACKEND": "none"}}
        elif name == "playwright":
            servers[name] = {"command": "npx", "args": ["--yes", PLAYWRIGHT_PACKAGE]}
        else:
            servers[name] = {"url": REMOTE_URLS[name]}
    if client == "codex":
        text = "\n".join(f"[mcp_servers.{name}]\n" + "\n".join(
            f"{key} = " + ("{ " + ", ".join(f"{k} = {json.dumps(v)}" for k, v in value.items()) + " }"
                           if isinstance(value, dict) else json.dumps(value))
            for key, value in server.items()) + "\n"
            for name, server in servers.items())
        return Path(".codex/config.toml"), text.encode("utf-8")
    if client == "opencode":
        config = {"mcp": {name: ({"type": "remote", **server, "enabled": True} if "url" in server
                                 else {"type": "local", "command": [server["command"], *server["args"]],
                                       **({"environment": server["env"]} if "env" in server else {}),
                                       "enabled": True}) for name, server in servers.items()}}
        path = "opencode.json"
    else:
        for server in servers.values():
            if client == "gemini" and "url" in server:
                server["httpUrl"] = server.pop("url")
            elif client in ("claude", "cline"):
                server["type"] = ("http" if client == "claude" else "streamableHttp") if "url" in server else "stdio"
        config = {"mcpServers": servers}
        path = {"claude": ".mcp.json", "gemini": ".gemini/settings.json",
                "cline": ".cline/localharness.mcp.example.json",
                "generic": ".localharness/mcp.example.json"}[client]
    return Path(path), (json.dumps(config, indent=2) + "\n").encode("utf-8")


def merge(destination: Path, content: bytes, client: str, remove: list[str]) -> bytes:
    """Add project servers while preserving unrelated settings and credentials."""
    if not destination.exists():
        return content
    original = destination.read_text(encoding="utf-8")
    if client == "codex":
        # Do not attempt to rewrite arbitrary TOML without a parser on Python 3.10.
        if content.strip() and content.decode().strip() not in original:
            raise ValueError(f"Existing file differs: {destination}; merge the selected MCP tables manually.")
        for name in remove:
            pattern = rf"(?ms)^\[mcp_servers\.{re.escape(name)}(?:\.[^\]]+)?\]\s*\n.*?(?=^\[|\Z)"
            original = re.sub(pattern, "", original)
        return original.encode("utf-8")
    try:
        existing, selected = json.loads(original), json.loads(content)
        key = "mcp" if client == "opencode" else "mcpServers"
        if not isinstance(existing, dict):
            raise ValueError("MCP settings must be objects")
        servers = existing.setdefault(key, {})
        if not isinstance(servers, dict):
            raise ValueError("MCP settings must be objects")
        for name in remove:
            servers.pop(name, None)
        for name, server in selected[key].items():
            if name in servers and any(servers[name].get(k) != v for k, v in server.items()):
                raise ValueError(f"merge conflicting MCP server {name!r} manually")
            servers[name] = {**server, **servers.get(name, {})}
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"Existing file differs: {destination}; {exc}") from exc
    return (json.dumps(existing, indent=2) + "\n").encode("utf-8")
