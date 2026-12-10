---
name: shared-context
description: Coordinate cross-repository tasks and agent handovers through a shared Linear issue or a local handover file, preserving decisions and verification evidence.
---

# Shared context across agents

Use the named task or handover as the shared record. With a connected Linear
server, inspect its advertised tools and read the issue, related issues and
linked repository documentation. Confirm the workspace/project before publishing
updates within the user's authorized task. A connection alone does not share
private conversation history or lock files against concurrent agents.

Before editing, identify the affected repos, starting commits, existing work,
owner and current status. Read versioned contracts and scientific assumptions
from their source repositories. Check whether another agent owns overlapping
work; coordinate instead of silently editing its files.

When handing over, record the goal, repo/branch/commit, changed interfaces,
decisions and reasons, commands actually run, test outcomes, artifact paths,
remaining limitations and next action. Use [the handover template](references/handover.md).
Link evidence and keep the record concise. Mark superseded decisions explicitly;
do not overwrite another agent's update based on an older snapshot.

Keep private research context in the authorized private project. Reference
datasets and credentials by location; never paste tokens, private data or full
logs into a public issue or this public skill collection. A code test is not
evidence that a WRF/OpenFAST simulation or physical validation ran.

If Linear is unavailable, write the handover under
`.localharness/handovers/` in the working project or a user-selected shared
location. Label it LOCAL ONLY / NOT SYNCED and report the path. Do not claim
that other agents received it. Resume synchronization only with a real connection.
