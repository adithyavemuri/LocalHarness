---
name: skill-creator
description: Create or update portable agent skills, including scoped instructions, reusable resources and validation for the project's chosen client.
---

# Create and maintain skills

LocalHarness adaptation of [OpenAI's skill-creator](https://github.com/openai/skills/tree/main/skills/.system/skill-creator).
The original guidance is retained in [UPSTREAM-SKILL.md](UPSTREAM-SKILL.md);
scripts and references are pinned in UPSTREAM.json with their original licence.

1. Establish the task the skill should handle, its boundary and the target
   client's discovery directory. Use the user's chosen project path. For this
   harness, edit the canonical `local_skills/workspace/.agents/skills/` bundle;
   exports belong in `.claude/skills/` for Claude or `.agents/skills/` otherwise.
2. Keep the entrypoint concise: a discriminating name/description, essential
   workflow and links to resources needed only for specific tasks. Preserve
   explicit user instructions, host permissions and project guidelines.
3. Use `scripts/init_skill.py NAME --path DIRECTORY` for a new skill when its
   scaffold helps; do not reinitialize an existing skill. These Python helpers
   require PyYAML. LocalHarness's managed Graphify environment includes it;
   offline-only users need an interpreter with PyYAML installed separately.
4. Put repeated deterministic work in scripts and test it with representative
   inputs. Read [references/openai_yaml.md](references/openai_yaml.md) only when
   creating Codex-specific `agents/openai.yaml`; other clients need no such file.
5. Run `scripts/quick_validate.py PATH` using the same interpreter, then exercise
   the skill's actual scripts and check resource links. Validation of formatting
   does not establish model compliance or the quality of generated work.
6. Update the harness README introduction/catalog, SKILLS.md and affected setup
   examples/changelog with any new name, dependency, opt-out or behavior. Carry
   these obligations into authorized subagent work and check the final result.

Use the retained upstream guide for detailed authoring examples. Its references
to Codex defaults are not a requirement to install into a global Codex directory
when another client or destination was requested. Do not copy credentials,
private histories or machine-specific paths into a public skill.
