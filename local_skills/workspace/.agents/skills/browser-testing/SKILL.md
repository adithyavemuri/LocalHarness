---
name: browser-testing
description: Verify browser interfaces and generated HTML reports with Playwright, including controls, downloads, console errors and scientific visualization checks.
---

# Browser verification

Use an existing project test suite first. For exploratory checks, prefer an
installed `playwright-cli` for concise interactions; use a connected Playwright
MCP server when persistent inspection is useful. Source:
https://github.com/microsoft/playwright-mcp and https://github.com/microsoft/playwright-cli.
Read installed CLI help or advertised tool schemas before choosing commands.
Setup of this skill alone installs neither the browser nor the CLI/MCP runtime.

Identify the page and acceptance criteria. Use an isolated browser context and
a disposable output directory. With CLI automation, use a task-specific session
and close only that session. Avoid using the user's personal browser profile.
Start a local server only when needed and stop only processes you started.

Check the relevant controls, keyboard access, loading/error states, responsive
layout, console errors and failed requests. For downloads, inspect the actual
file's contents or schema, not just the presence of a download link. Save
screenshots or traces when they substantiate a finding. Turn repeated checks
into normal project tests where that improves regression coverage.

For maps, WebGL and canvas, accessibility snapshots alone cannot establish
rendering correctness. Inspect screenshots and relevant runtime errors. For
scientific displays, verify units, axes, legends, colour ranges, missing-data
labels and data provenance against a known fixture. A screenshot does not
validate equations or physical results. Keep software-rendering fallback
explicit and isolated if needed.

If browser automation is unavailable, report the missing dependency and the
checks not performed. HTTP health alone is not evidence that clicking or
rendering worked. Do not report a visual check without viewing the output.
