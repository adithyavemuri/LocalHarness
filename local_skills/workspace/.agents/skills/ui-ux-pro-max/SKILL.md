---
name: ui-ux-pro-max
description: Design or improve shared application interfaces, design systems, accessibility and scientific dashboards using the bundled offline UI UX Pro Max search catalogs.
license: MIT
---

# UI UX Pro Max for a combined workspace

Adapted from https://github.com/nextlevelbuilder/ui-ux-pro-max-skill. The offline
Python search engine, catalogs and supporting references are bundled at the
commit recorded in UPSTREAM.json, with the original licence in LICENSE.txt.
Read [the combined-interface guide](references/combined-ui.md) for a UI spanning
several packages. Read [the original skill](UPSTREAM-SKILL.md) only when detailed
search, token export or persistence options are needed.

Inspect the existing UI, package boundaries and user workflows before choosing
a stack or visual system. Preserve established design decisions. Identify the
primary task and target environment; do not assume a web framework or require
a new service just to unify navigation.

Run the bundled tool from this skill directory, or use its quoted absolute path
to keep the shell in the project. Python 3 is the only runtime dependency:

```bash
python3 scripts/search.py "scientific operations dashboard" --design-system -p "Combined Workspace"
python3 scripts/search.py "keyboard focus" --domain ux -n 3
python3 scripts/search.py "time series uncertainty" --domain chart -n 3
```

Use a design-system query for a new shared visual direction, a focused domain
query for a component concern, and `--stack` only for the detected/chosen stack.
Inspect relevance before applying a result; narrow a mismatched query once,
then disclose any fallback. Catalog guidance is advisory, including its generic
category priorities. Scientific units, provenance, uncertainty, readable axes
and correct colour semantics take precedence over decorative styling.

Read an existing `design-system/<project-slug>/MASTER.md` before generating
another system. Persist only a chosen design, with an explicit project output
directory. Preserve existing master/page/token files unless their replacement
is within the user's authorized changes; the default CLI skips existing files.
Keep raw project data out of persisted prompts and design references.

Use a connected design-reference tool only when it benefits the task. Validate
implemented interactions, responsive states, downloads and rendering with actual
browser checks. A generated style report does not prove accessibility or
scientific correctness; report what was actually checked.
