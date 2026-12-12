"""Shared skill instructions and workspace setup, independent of model selection."""
from __future__ import annotations

from pathlib import Path
import json
import shutil
import time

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
    policy = (PACK / ".localharness/skills.md").read_text(encoding="utf-8")
    return "\n\n".join([policy, *(read_skill(name) for name in names)])


def installed_skill_names(workspace: Path, client: str = "opencode") -> tuple[str, ...]:
    folder = ".claude/skills" if client == "claude" else ".agents/skills"
    return tuple(name for name in skill_names()
                 if (workspace / folder / name / "SKILL.md").is_file())


def exclusion_file(workspace: Path, client: str) -> Path:
    return workspace / ".localharness" / ("excluded-claude.json" if client == "claude" else "excluded-agents.json")


def excluded_skill_names(workspace: Path, client: str) -> set[str]:
    path = exclusion_file(workspace.expanduser().resolve(), client)
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError(f"Refusing a symlinked skill selection: {path}")
    if not path.exists():
        return set()
    names = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(names, list) or any(not isinstance(name, str) for name in names):
        raise ValueError(f"Expected a list of excluded skill names: {path}")
    return set(names)


def install(workspace: Path, dry_run: bool = False, client: str = "opencode",
            skills: list[str] | tuple[str, ...] | None = None,
            tools: list[str] | None = None, reviewer: str | None = None,
            exclude_skills: list[str] | None = None, update: bool = False) -> list[Path]:
    if client not in CLIENTS:
        raise ValueError(f"Client must be one of {', '.join(CLIENTS)}.")
    names = set(skill_names() if skills is None else skills)
    excluded = set(exclude_skills or [])
    if excluded - set(skill_names()):
        raise ValueError("Unknown excluded skill; use --list to see available skills.")
    names -= excluded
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
    merged = set()
    bundled = set()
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
            content = source.read_bytes()
            destination = workspace / relative
            if relative == Path(".localharness/.gitignore") and destination.is_file() and not destination.is_symlink() and not destination.parent.is_symlink():
                original = destination.read_text(encoding="utf-8")
                extra = [line for line in content.decode().splitlines() if line not in original.splitlines()]
                content = (original + ("\n" if original and not original.endswith("\n") else "") +
                           "".join(line + "\n" for line in extra)).encode("utf-8")
                merged.add(destination)
            sources.append((content, destination))
            bundled.add(destination)
    # Native instruction files load the shared policy without replacing user rules.
    instruction = {"claude": "CLAUDE.md", "gemini": "GEMINI.md"}.get(client, "AGENTS.md")
    destination = workspace / instruction
    if destination.is_symlink():
        raise ValueError(f"Refusing to write through a symlink: {destination}")
    if destination.exists() and not destination.is_file():
        raise ValueError(f"Expected a file: {destination}")
    existing = destination.read_text(encoding="utf-8") if destination.exists() else ""
    policy = PACK / ".localharness/skills.md"
    relative_policy = policy.relative_to(workspace) if policy.is_relative_to(workspace) else Path(".localharness/skills.md")
    link = f"@{relative_policy.as_posix()}" if client == "claude" else f"Read `{relative_policy.as_posix()}` and follow its applicable project guidelines."
    block = f"<!-- LocalHarness -->\n{link}\n<!-- /LocalHarness -->"
    start, end = "<!-- LocalHarness -->", "<!-- /LocalHarness -->"
    if start in existing or end in existing:
        if existing.count(start) != 1 or existing.count(end) != 1 or existing.index(end) < existing.index(start):
            raise ValueError(f"Malformed LocalHarness instruction block: {destination}")
        before, tail = existing.split(start)
        _, after = tail.split(end)
        content = before + block + after
    else:
        separator = "" if not existing or existing.endswith("\n\n") else "\n" if existing.endswith("\n") else "\n\n"
        content = existing + separator + block + "\n"
    sources.append((content.encode("utf-8"), destination))
    merged.add(destination)
    if exclude_skills is not None:
        destination = exclusion_file(workspace, client)
        sources.append(((json.dumps(sorted(excluded), indent=2) + "\n").encode("utf-8"), destination))
        merged.add(destination)
    removed_tools = sorted(excluded & {"graphify", "context7"})
    if set(tools or []) & excluded:
        raise ValueError("An excluded skill cannot also be selected as an MCP tool.")
    if tools:
        from .connections import configuration, merge
        relative, content = configuration(client, tools, workspace)
        destination = workspace / relative
        if not any(path.is_symlink() for path in (destination, *destination.parents) if path != workspace):
            content = merge(destination, content, client, removed_tools)
        merged.add(destination)
        sources.append((content, workspace / relative))
    elif removed_tools:
        from .connections import configuration, merge
        relative, content = configuration(client, [], workspace)
        destination = workspace / relative
        if destination.is_file() and not any(path.is_symlink() for path in (destination, *destination.parents) if path != workspace):
            sources.append((merge(destination, content, client, removed_tools), destination))
            merged.add(destination)
    if reviewer:
        source = Path(__file__).resolve().parents[1] / "integrations/review/coderabbit.yaml"
        sources.append((source.read_bytes(), workspace / ".coderabbit.yaml"))
    # Explicit opt-outs remove only recognised skill resources. Modified files
    # need --update, which preserves a backup before refreshing/removing them.
    removals = []
    folder = workspace / (".claude/skills" if client == "claude" else ".agents/skills")
    for name in sorted(excluded):
        root = folder / name
        for path in (root, *root.parents):
            if path == workspace:
                break
            if path.is_symlink():
                raise ValueError(f"Refusing to remove through a symlink: {path}")
        if root.exists():
            if not root.is_dir():
                raise ValueError(f"Expected a skill directory: {root}")
            for path in root.rglob("*"):
                if path.is_symlink():
                    raise ValueError(f"Refusing to remove a symlink: {path}")
                if path.is_file():
                    source = SKILLS / name / path.relative_to(root)
                    if not source.is_file() or source.read_bytes() != path.read_bytes():
                        if not update:
                            raise ValueError(f"Existing file differs: {path}; use --update to back it up first.")
            removals.append(root)
    backups = []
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
                if not destination.is_file() or not (destination in merged or (update and destination in bundled)):
                    raise ValueError(f"Existing file differs: {destination}; merge the pack manually or use --update for bundled skills.")
                pending.append((content, destination))
                backups.append(destination)
        else:
            pending.append((content, destination))
    backup_root = workspace / ".localharness/backups" / str(time.time_ns())
    if (backups or removals) and not dry_run:
        for path in (backup_root.parent, *backup_root.parent.parents):
            if path == workspace:
                break
            if path.is_symlink():
                raise ValueError(f"Refusing a symlinked backup directory: {path}")
        for source in [*backups, *removals]:
            target = backup_root / source.relative_to(workspace)
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
        for source in removals:
            shutil.rmtree(source)
    for content, destination in pending:
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("wb" if destination in backups else "xb") as stream:
                stream.write(content)
    return [destination for _, destination in pending] + removals
