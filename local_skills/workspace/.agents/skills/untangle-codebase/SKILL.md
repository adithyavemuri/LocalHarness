---
name: untangle-codebase
description: Assess code coupling and plan or execute a bounded refactor when the user requests structural cleanup or a change requires it.
---

# Untangle a codebase within the agreed scope

Adaptation of [caldoai/skills](https://github.com/caldoai/skills/tree/main/skills/untangle-codebase).
The pinned original is [UPSTREAM-SKILL.md](UPSTREAM-SKILL.md), with MIT licence
and hashes in UPSTREAM.json. This adapter limits its whole-repository rewrite
instructions to the user's authorized scope; installing it requests no refactor.

Before a structural change, query this project's Graphify graph when connected,
then verify the affected source, callers and tests. If no graph is available,
report it and use scoped source searches. Never borrow another project's graph.

Record concrete problems in the requested area: duplicated decisions that must
change together, hidden call-order assumptions, dependencies on volatile
internals, and unused flexibility directly relevant to the task. Cite paths
and explain the observed behavior. Propose the smallest fix behind each issue.
Do not treat every conditional, retry or exception handler as a defect.

For an ordinary bug fix, use this as a short design check, not permission for
adjacent cleanup. For an explicitly requested broad refactor, consult the
upstream decision-log workflow. Preserve unrelated comments/tests/code unless
the user authorizes changing them. Use independent subagent review only when
delegation is authorized; otherwise perform the review sequentially.

Verify intended behavior before and after the change with relevant tests and
caller checks. Refresh the graph after structural edits. Update README/setup
documentation when interfaces or behavior change; give delegated agents the
same requirements. Report unresolved coupling and verification limits rather
than claiming the repository is universally clean or generated code is correct.
