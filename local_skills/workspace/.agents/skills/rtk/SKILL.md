---
name: rtk
description: Reduce verbose development-command output with an installed RTK CLI while preserving raw diagnostics and measuring savings on the actual task.
---

# Optional RTK command filtering

Source: https://github.com/rtk-ai/rtk. RTK is a separate executable, not bundled
with this skill. Its editions have different licences; check the pinned edition
before redistribution. The LocalHarness wrapper uses explicit command filtering,
without installing hooks, an API proxy or alternate inference providers.

From the LocalHarness checkout:

```bash
python3 -m local_skills.rtk --cwd /path/to/project -- git status --short
python3 -m local_skills.rtk --cwd /path/to/project -- git diff --stat
python3 -m local_skills.rtk --cwd /path/to/project --raw -- git diff
```

The wrapper supports selected Git inspection commands. Use an installed RTK
directly for other documented filters after checking its help. If RTK is
missing, report that dependency; use the explicit `--raw` path if appropriate.
Do not quietly report an unfiltered command as a compression success.

Use raw output for compiler/solver debugging, scientific diagnostics, data
exports and machine-parsed pipelines. A condensed summary can hide important
warnings. Never pipe filtered output into a scientific input or treat fewer
output lines as proof of correctness.

Compare representative commands with and without filtering, preserving full
evidence in the project when needed. Inspect `rtk gain` for its estimates and
use provider-reported usage when available for total session cost. Reduced
command output is only one part of input tokens and total cost. Report actual
measurements, including any extra retries or missed diagnostics.
