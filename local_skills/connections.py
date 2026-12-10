"""Project-scoped MCP configuration; no authentication or downloads at setup."""
import json
from pathlib import Path

TOOLS = ("context7", "linear", "playwright", "mobbin")
REMOTE_URLS = {"context7": "https://mcp.context7.com/mcp", "linear": "https://mcp.linear.app/mcp",
               "mobbin": "https://api.mobbin.com/mcp"}
PLAYWRIGHT_PACKAGE = "@playwright/mcp@0.0.86"


def configuration(client: str, tools: list[str]) -> tuple[Path, bytes]:
    unknown = set(tools) - set(TOOLS)
    if unknown:
        raise ValueError(f"Unknown tools: {', '.join(sorted(unknown))}")
    servers = {}
    for name in sorted(set(tools)):
        if name == "playwright":
            servers[name] = {"command": "npx", "args": ["--yes", PLAYWRIGHT_PACKAGE]}
        else:
            servers[name] = {"url": REMOTE_URLS[name]}
    if client == "codex":
        text = "\n".join(f"[mcp_servers.{name}]\n" + "\n".join(
            f"{key} = {json.dumps(value)}" for key, value in server.items()) + "\n"
            for name, server in servers.items())
        return Path(".codex/config.toml"), text.encode("utf-8")
    if client == "opencode":
        config = {"mcp": {name: ({"type": "remote", **server, "enabled": True} if "url" in server
                                 else {"type": "local", "command": [server["command"], *server["args"]],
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
