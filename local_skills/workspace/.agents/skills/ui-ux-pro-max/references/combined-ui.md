# One interface across independent packages

Start from the user journey and actual package capabilities. Candidate workflows
include preparing a WRF case, running experiments, inspecting wind/turbine
results, browsing an Atlas, and launching local AI/audio tools. Include the
packages selected for this UI; do not add every repository automatically.

## Shared structure

Use consistent project/workspace selection, navigation, typography, spacing,
forms and status vocabulary. Keep package-specific controls and scientific
choices visible within their workflow. Preserve independent CLIs and readable
configuration files; a shared UI should call their supported boundaries rather
than duplicate numerical methods or assume they share one Python environment.

Separate configuration, plan/preflight, execution and results. The screen should
distinguish a missing installation, missing credentials, a ready backend, a
queued/running job, failure, cancellation and completion. Offer an explanation
and a concrete next action for unsupported/unavailable capabilities. Do not
show an action as available merely because a navigation item exists.

Expose a run's identity, package/version, inputs, logs and outputs. Preserve
existing workspaces and completed artifacts. Long-running operations need
truthful progress, retained diagnostics, a clear way to stop the selected owned
job and a useful recovery path. Avoid fabricated percentages or a global stop
button that terminates unrelated user processes. Make heavy model downloads,
solver runs and concurrent GPU usage explicit actions with visible resource costs.

## Scientific results

Show units, coordinate/height/time conventions, provenance, missing values and
the applicable validity limits. Use consistent scales when comparing results;
label intentional changes. Distinguish reference-derived surrogate curves from
validated turbine performance, and test/preflight success from a completed
solver run. Short WRF periods are not annual AEP. Unknown or NOT RUN validation
must remain visible rather than becoming a green success card.

Maps and plots need legible legends, accessible colour choices and an alternative
way to inspect important values. Avoid encoding status or scientific meaning by
colour alone. Keep audio/model-generation outputs separate from scientific
simulation evidence even when they share the same application shell.

## Deliverable and checks

For a design task, produce the shared navigation/workflow outline, component
and token choices, and the relevant empty/loading/error/completed states. Record
design decisions in the UI project's existing documentation or design-system
files. Use Mobbin references only when connected and useful, citing source links
and adapting patterns to the actual desktop/scientific task.

For implementation, exercise a representative journey using known fixtures:
configure, preflight, execute only when authorized, inspect outputs and download
the expected artifact. Check keyboard navigation, layout at the intended screen
sizes, interrupted/failed jobs and unavailable packages. Verify actual map/WebGL
rendering and downloaded data, not just HTTP health or a screenshot of the shell.
