"""Install shared skills or print their instructions without starting a model."""
import argparse
from pathlib import Path
import subprocess

from . import CLIENTS, excluded_skill_names, install, instructions, skill_names
from .connections import TOOLS


def main(default_client: str = "opencode"):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--workspace", type=Path, help="Install into an existing project")
    actions.add_argument("--list", action="store_true", help="List bundled skills")
    actions.add_argument("--prompt", nargs="+", choices=skill_names(), metavar="SKILL",
                         help="Print full instructions for a CLI/browser host to load before inference")
    parser.add_argument("--client", choices=CLIENTS, default=default_client,
                        help="Default: managed OpenCode; other targets export skills without a model server")
    parser.add_argument("--skills", nargs="+", choices=skill_names(), help="Copy only these skills (default: all)")
    parser.add_argument("--exclude-skills", nargs="+", choices=skill_names(), default=[],
                        help="Opt out of skills; remove their previous exports and core MCP entries")
    parser.add_argument("--tools", nargs="+", choices=TOOLS, help="Add optional project MCP configuration")
    parser.add_argument("--reviewer", choices=("coderabbit",), help="Add the opt-in CodeRabbit pilot configuration")
    parser.add_argument("--dry-run", action="store_true", help="Show new files without writing anything")
    parser.add_argument("--offline", action="store_true", help="Export instructions only; skip automatic runtime setup and core MCP registration")
    parser.add_argument("--update", action="store_true", help="Back up and refresh changed bundled skill files")
    args = parser.parse_args()
    if args.dry_run and not args.workspace:
        parser.error("--dry-run requires --workspace")
    if (args.skills or args.exclude_skills or args.tools or args.reviewer or args.offline or args.update) and not args.workspace:
        parser.error("Setup options require --workspace")
    if args.list:
        print("\n".join(skill_names()))
        return
    if args.prompt:
        print(instructions(args.prompt))
        return
    try:
        excluded = (excluded_skill_names(args.workspace, args.client) - set(args.skills or [])) | set(args.exclude_skills)
        names = set(args.skills or skill_names()) - excluded
        tools = set(args.tools or [])
        if not args.offline:
            tools |= names & {"graphify", "context7"}
        options = dict(client=args.client, skills=args.skills, tools=sorted(tools), reviewer=args.reviewer,
                       exclude_skills=sorted(excluded), update=args.update)
        # Preflight the complete workspace plan before any download or write.
        install(args.workspace, dry_run=True, **options)
        if "graphify" in tools and not args.offline:
            from . import graphify_runtime
            graphify_runtime.validate_graph(args.workspace.expanduser().resolve())
            graphify_runtime.ensure(dry_run=args.dry_run)
        if args.client == "opencode" and not args.offline:
            import opencode_client
            opencode_client.ensure(dry_run=args.dry_run)
        paths = install(args.workspace, args.dry_run, **options)
        if "graphify" in tools and not args.offline:
            graphify_runtime.build(args.workspace.expanduser().resolve(), dry_run=args.dry_run)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")
    for path in paths:
        print(f"{'Would change' if args.dry_run else 'Changed'}: {path}")
    print(f"{len(paths)} workspace paths changed. Identical files are kept; modified files are backed up. No global IDE settings changes.")
    if tools:
        print(f"MCP configuration {'preview' if args.dry_run else 'prepared'}; "
              "restart your client and approve project connections. Context7 uses a remote service, not a local download.")
    if args.offline:
        print("Offline instruction export: no runtime installed or graph built; explicitly selected MCP settings may reference missing tools.")
    if excluded:
        print("Opted out (remembered for this project): " + ", ".join(sorted(excluded)))
    if args.reviewer:
        print("CodeRabbit pilot: enroll its GitHub App for the selected repo; label pilot PRs review-ready.")
    if args.client == "cline":
        print("MCP configuration is an example only; see integrations/cline/README.md.")
    elif args.client == "opencode":
        print("Offline OpenCode instruction export; runtime installation skipped." if args.offline else
              "OpenCode setup preview." if args.dry_run else
              "OpenCode ready. Launch a model with manage_models.py --start PRESET --workspace PATH.")
    elif args.client in ("codex", "claude", "gemini"):
        print(f"{args.client} {'setup preview' if args.dry_run else 'project skills ready'}; "
              "see SKILLS.md for trust, authentication and verification.")


if __name__ == "__main__":
    main()
