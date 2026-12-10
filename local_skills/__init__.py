"""Shared skill instructions and workspace setup, independent of model selection."""
from __future__ import annotations

from pathlib import Path

PACK = Path(__file__).resolve().parent / "workspace"
SKILLS = PACK / ".agents/skills"
CLINE_PACK = Path(__file__).resolve().parents[1] / "integrations/cline/workspace"
OPENCODE_PACK = Path(__file__).resolve().parents[1] / "integrations/opencode/workspace"
CLIENTS = ("opencode", "cline", "codex", "claude", "gemini", "generic")


def skill_names() -> tuple[str, ...]:
    return tuple(sorted(path.parent.name for path in SKILLS.glob("*/SKILL.md")))


def read_skill(name: str) -> str:
    if name not in skill_names():
        raise ValueError(f"Unknown skill {name!r}; choose from {', '.join(skill_names())}")
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def instructions(names: list[str]) -> str:
    """Load requested skills before inference, for a host's system/user message."""
    return "\n\n".join(read_skill(name) for name in names)


def installed_skill_names(workspace: Path, client: str = "opencode") -> tuple[str, ...]:
    folder = ".claude/skills" if client == "claude" else ".agents/skills"
    return tuple(name for name in skill_names()
                 if (workspace / folder / name / "SKILL.md").is_file())


def install(workspace: Path, dry_run: bool = False, client: str = "opencode",
            skills: list[str] | tuple[str, ...] | None = None,
            tools: list[str] | None = None, reviewer: str | None = None) -> list[Path]:
    if client not in CLIENTS:
        raise ValueError(f"Client must be one of {', '.join(CLIENTS)}.")
    names = set(skill_names() if skills is None else skills)
    if not names or names - set(skill_names()):
        raise ValueError("Select one or more known skills; use --list to see them.")
    if reviewer not in (None, "coderabbit"):
        raise ValueError("Reviewer must be coderabbit.")
    workspace = workspace.expanduser().resolve()
    if not workspace.is_dir():
        raise ValueError(f"Workspace must be an existing directory: {workspace}")
    pending = []
    # Check the entire plan before creating files, including parent conflicts.
    packs = [PACK]
    if client in ("cline", "opencode"):
        packs.append(CLINE_PACK if client == "cline" else OPENCODE_PACK)
    sources = []
    for pack in packs:
        for source in sorted(pack.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(pack)
            if "__pycache__" in relative.parts or source.suffix in (".pyc", ".pyo"):
                continue
            if relative.parts[:2] == (".agents", "skills"):
                if relative.parts[2] not in names:
                    continue
                if client == "claude":
                    relative = Path(".claude", *relative.parts[1:])
            sources.append((source.read_bytes(), workspace / relative))
    if tools:
        from .connections import configuration
        relative, content = configuration(client, tools)
        sources.append((content, workspace / relative))
    if reviewer:
        source = Path(__file__).resolve().parents[1] / "integrations/review/coderabbit.yaml"
        sources.append((source.read_bytes(), workspace / ".coderabbit.yaml"))
    for content, destination in sources:
        for path in (destination, *destination.parents):
            if path == workspace:
                break
            if path.is_symlink():
                raise ValueError(f"Refusing to write through a symlink: {path}")
            if path != destination and path.exists() and not path.is_dir():
                raise ValueError(f"Expected a directory: {path}; merge the pack manually.")
        if destination.exists():
            if not destination.is_file() or destination.read_bytes() != content:
                raise ValueError(f"Existing file differs: {destination}; merge the pack manually.")
        else:
            pending.append((content, destination))
    for content, destination in pending:
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(content)
    return [destination for _, destination in pending]
