"""Install shared skills or print their instructions without starting a model."""
import argparse
from pathlib import Path
import subprocess

from . import CLIENTS, install, instructions, skill_names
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
    parser.add_argument("--tools", nargs="+", choices=TOOLS, help="Add optional project MCP configuration")
    parser.add_argument("--reviewer", choices=("coderabbit",), help="Add the opt-in CodeRabbit pilot configuration")
    parser.add_argument("--dry-run", action="store_true", help="Show new files without writing anything")
    args = parser.parse_args()
    if args.dry_run and not args.workspace:
        parser.error("--dry-run requires --workspace")
    if (args.skills or args.tools or args.reviewer) and not args.workspace:
        parser.error("--skills, --tools and --reviewer require --workspace")
    if args.list:
        print("\n".join(skill_names()))
        return
    if args.prompt:
        print(instructions(args.prompt))
        return
    try:
        options = dict(client=args.client, skills=args.skills, tools=args.tools, reviewer=args.reviewer)
        if args.client == "opencode":
            import opencode_client
            install(args.workspace, dry_run=True, **options)
            opencode_client.ensure(dry_run=args.dry_run)
        paths = install(args.workspace, args.dry_run, **options)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")
    for path in paths:
        print(f"{'Would copy' if args.dry_run else 'Copied'}: {path}")
    print(f"{len(paths)} new workspace files. Identical files are kept. No global IDE settings changes.")
    if args.tools:
        print(f"MCP configuration {'preview' if args.dry_run else 'prepared'}; "
              "authorize connections in your client. Setup did not contact services.")
    if args.reviewer:
        print("CodeRabbit pilot: enroll its GitHub App for the selected repo; label pilot PRs review-ready.")
    if args.client == "cline":
        print("MCP configuration is an example only; see integrations/cline/README.md.")
    elif args.client == "opencode":
        print("OpenCode setup preview." if args.dry_run else
              "OpenCode ready. Launch a model with manage_models.py --start PRESET --workspace PATH.")
    elif args.client in ("codex", "claude", "gemini"):
        print(f"{args.client} {'setup preview' if args.dry_run else 'project skills ready'}; "
              "see SKILLS.md for trust, authentication and verification.")


if __name__ == "__main__":
    main()
