---
name: code-review
description: Review changes or triage CodeRabbit and Greptile findings against source and tests, with extra checks for scientific and cross-repository contracts.
---

# Evidence-based code review

Identify the exact base/head commits and the user's review scope. Read the diff,
its callers and relevant tests. Separate concrete defects from preferences;
report file/line, trigger, consequence and supporting evidence. When the task is
review-only, report findings without changing the implementation.

If CodeRabbit or Greptile is connected, read findings for the current commit.
Check each against source and reproduce meaningful defects where practical.
Classify findings as confirmed, unsupported or needing investigation; explain
disagreements rather than accepting every suggested edit. Apply fixes only
within an authorized implementation task, then rerun the relevant checks.
Report unresolved findings and stop when the bounded review is complete; do not
enter an automatic repair/review loop or merge based only on a bot's verdict.

For WRF/OpenFAST/wind-energy work, inspect units, coordinate conventions,
time versus annual aggregation, missing values, numerical tolerances,
provenance and downstream file/schema compatibility. Distinguish software
regression tests from solver execution and physical validation. Inspect
cross-repo contracts at the commits actually used, rather than assuming all
checkouts have the latest schema.

The optional CodeRabbit configuration starts a pilot on PRs labelled
`review-ready`, after the GitHub App has been enrolled for the selected repo.
The file alone does not enroll the app or run a review. Without a service,
perform a source-based review and label the service check NOT RUN.

For a pilot, compare genuine defects found, false positives, missed defects and
review/fix time on representative changes, including numerical and Fortran code.
Choose a service from that evidence rather than vendor benchmark claims.
Sources: https://docs.coderabbit.ai/reference/configuration and https://www.greptile.com/.
