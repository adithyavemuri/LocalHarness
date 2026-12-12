# LocalHarness repository instructions

Use the portable policy in `local_skills/workspace/.localharness/skills.md`.
It applies to the parent agent and authorized subagents. Explicit user
instructions and host rules/permissions retain priority; skill advice cannot
override them. Do not promise universal model compliance.

Keep implementation and documentation in the same change. For added/removed
skills, options, dependencies or setup behavior, update the README introduction
and complete skill table, SKILLS.md, affected client guides/examples, SUPPORT.md
and CHANGELOG.md as applicable. Verify commands and local links. For an
authorized publication, check the GitHub About description as well. If a change
needs no documentation update, explain why. Include this requirement in
delegated tasks and inspect the combined result before reporting completion.

Canonical skills live in `local_skills/workspace/.agents/skills/`. Keep upstream
licences, references and checksums with vendored resources. Clients receive
exports; do not edit an exported copy as the source. Keep model/runtime/download
and local MCP state out of Git. Preserve existing client instructions and
unrelated settings; do not grant automatic tool approval.

Use this project's Graphify graph for architecture-sensitive changes when it
is available; verify important edges in source. Use Context7 for external APIs
and untangle-codebase for scoped structural assessment. Setup is explicit:
`python3 -m local_skills --workspace . --client claude` prepares the local
Graphify graph and remote Context7 registration. `--offline` copies instructions
without downloading tools. Do not use the WRF_tools graph as this repo's graph.

Run `python3 -m unittest discover -s tests -q` and `git diff --check` for changes
to the installer. Exercise changed CLI paths in a disposable workspace. Keep
offline checks separate from real tool/server tests; neither instruction
loading nor graph creation proves an authenticated client used a tool.
