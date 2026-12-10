# LocalHarness skill discovery

Use the client's skill catalog to select relevant installed skills. Read a
skill's SKILL.md when it applies, then only its necessary supporting files.
If native discovery is unavailable, inspect `.agents/skills/*/SKILL.md`
(`.claude/skills/*/SKILL.md` for Claude Code) for names and descriptions first.
Do not load every skill body for an unrelated task.

Skill instructions describe workflows. Actual tool execution requires the
corresponding connection or executable and the client's normal permissions.
Report the tools and verification that actually ran.
