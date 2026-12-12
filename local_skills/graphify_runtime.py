"""Pinned, package-local Graphify installation and local-only project indexing."""
import json
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.9.92"  # Python 3.10-compatible release exercised in this workspace.
WHEEL = ("https://files.pythonhosted.org/packages/e4/36/"
         "7ddd7a7351f37787b095c7cd62ff48f456c5c3bb991e38614f85cb5b4fa1/"
         "graphifyy-0.9.92-py3-none-any.whl"
         "#sha256=9722846e627a369150107dd792145c3e3a53e3d3da46f7a7bff9f96b75da857c")


def executable(name: str) -> Path:
    folder = ROOT / "runtime" / f"graphify-{VERSION}"
    return folder / ("Scripts" if os.name == "nt" else "bin") / (name + ".exe" if os.name == "nt" else name)


def graph_path(workspace: Path) -> Path:
    return workspace.expanduser().resolve() / ".localharness/graphify-out/graph.json"


def environment() -> dict:
    # Do not let an inherited Graphify setting redirect output or enable a backend.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GRAPHIFY_")}
    env.update(GRAPHIFY_BACKEND="none", PYTHONHASHSEED="0")
    return env


def validate_destination(path: Path, root: Path) -> None:
    for candidate in (path, *path.parents):
        if candidate == root:
            break
        if candidate.is_symlink():
            raise ValueError(f"Refusing a symlinked tool destination: {candidate}")
        if candidate != path and candidate.exists() and not candidate.is_dir():
            raise ValueError(f"Expected a tool directory: {candidate}")


def validate_graph(workspace: Path) -> None:
    graph = graph_path(workspace)
    validate_destination(graph, workspace)
    if graph.parent.is_dir() and any(path.is_symlink() for path in graph.parent.rglob("*")):
        raise ValueError(f"Refusing symlinks in the managed graph folder: {graph.parent}")


def ensure(dry_run: bool = False) -> None:
    python = executable("python")
    validate_destination(python, ROOT)
    check = ("import importlib.metadata as m; import graphify.serve, yaml; "
             f"assert m.version('graphifyy') == {VERSION!r}")
    if dry_run:
        print(f"Would install/verify Graphify {VERSION} with MCP in {python.parent.parent}")
        return
    if python.is_file():
        result = subprocess.run([str(python), "-c", check], capture_output=True, env=environment())
        if result.returncode == 0 and executable("graphify-mcp").is_file():
            return
    print(f"Installing Graphify {VERSION} and MCP locally (network required)...", flush=True)
    venv.EnvBuilder(with_pip=True).create(python.parent.parent)
    subprocess.run([str(python), "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
                    "--cache-dir", str(ROOT / "runtime/graphify-cache"),
                    "--index-url", "https://pypi.org/simple", f"graphifyy[mcp] @ {WHEEL}",
                    "PyYAML>=6,<7"], check=True, env=environment())
    subprocess.run([str(python), "-c", check], check=True, env=environment())
    if not executable("graphify-mcp").is_file():
        raise ValueError("Graphify installed without its MCP executable; setup is incomplete.")


def build(workspace: Path, dry_run: bool = False) -> None:
    graph = graph_path(workspace)
    validate_graph(workspace)
    if dry_run:
        print(f"Would build/refresh a local code-only graph: {graph}")
        return
    subprocess.run([str(executable("graphify")), "extract", ".", "--code-only",
                    "--out", str(graph.parent.parent), "--max-workers", "2"],
                   cwd=workspace, env=environment(), check=True)
    data = json.loads(graph.read_text(encoding="utf-8"))
    if not isinstance(data.get("nodes"), list):
        raise ValueError(f"Graphify did not produce a valid project graph: {graph}")
    print(f"Project graph ready: {len(data['nodes'])} nodes at {graph}")
