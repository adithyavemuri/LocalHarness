"""Explicit RTK Git-output filtering with an unfiltered escape hatch."""
import argparse
import shutil
import subprocess
import sys

GIT_INSPECTIONS = ("status", "diff", "log", "show")


def command(arguments: list[str], raw: bool = False) -> list[str]:
    if not arguments:
        raise ValueError("Supply a command after --.")
    if raw:
        return arguments
    if len(arguments) < 2 or arguments[0] != "git" or arguments[1] not in GIT_INSPECTIONS:
        raise ValueError("Filtering supports git status/diff/log/show; use --raw for other commands.")
    executable = shutil.which("rtk")
    if executable is None:
        raise ValueError("RTK is not installed on PATH. Install it explicitly or use --raw.")
    return [executable, *arguments]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", action="store_true", help="Run the original command without RTK")
    parser.add_argument("--cwd", help="Run in this project directory (default: current directory)")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    arguments = args.command[1:] if args.command[:1] == ["--"] else args.command
    try:
        return subprocess.call(command(arguments, args.raw), cwd=args.cwd)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    sys.exit(main())
