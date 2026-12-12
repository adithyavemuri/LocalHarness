# Changes

## Complete project setup and documentation — unreleased

- Promoted the full 14-skill catalog and per-skill dependencies to the README
  introduction; added skill-creator, scoped untangle-codebase, Google Research
  PaperOrchestra integration and the official OpenWorker harness-builder pack.
- Added automatic pinned Graphify/MCP installation and local code-only graph
  creation, plus Context7 remote registration, for selected skills in CLI setup.
  Retained `--offline` and the offline Python installer API.
- Linked shared guidelines into native client instructions, preserving existing
  text; added parent/subagent obligations to update README/setup docs and tests.
- Added `--exclude-skills` including previous-export removal and core MCP opt-outs,
  remembered choices and managed OpenCode handling, and `--update` with retained
  backups. Preserved unrelated JSON client settings
  and credentials; conflicting servers/TOML still require manual resolution.
- Kept host permissions, user instructions and client trust/approval controls
  above project guidance. Skill loading does not guarantee tool use or code quality.

## Combined-interface skills — unreleased

- Added UI UX Pro Max with a pinned MIT-licensed offline search runtime, design
  catalogs, source checksums and guidance for combined scientific/package UIs.
- Added a Mobbin reference-workflow skill and optional MCP export for every client.
- Excluded generated Python caches from skill exports; verified exported search,
  design-token generation, existing-design preservation and Mobbin transports.
- Kept Mobbin authentication and actual combined-UI implementation separate.

## Universal skills and shared workflows — unreleased

- Added Codex, Claude Code and Gemini CLI workspace exports, selected-skill
  installation and optional project MCP configuration for Linear/Playwright/Context7.
- Added shared-context, browser-testing, RTK and code-review workflows, a private
  local handover template and an opt-in CodeRabbit pilot configuration.
- Added explicit RTK Git-output filtering with raw execution, project directory
  selection and preserved child exit status; no hooks or proxy setup.
- Switched managed OpenCode to native skill discovery and on-demand body loading,
  verified against the pinned client. OpenCode/Cline support remains available.
- Kept new service authentication, reviewer enrollment and runtime downloads
  separate from native skill export. New live service workflows are not benchmarked.

## LocalHarness rename — unreleased

- Renamed the project from qwen-local to LocalHarness, including repository URLs,
  setup examples and documentation.
- Added `setup_localharness.sh` / `.ps1` and `start_localharness.sh` / `.ps1`
  as the primary commands; existing Qwen-named commands forward to them.
- Kept existing checkout paths, model preset names and `QWEN_*` environment
  variables compatible. OpenCode remains the default, and Cline remains supported.

## Shared skills and OpenCode default — unreleased

- Added a model-independent `local_skills` module for Qwen, Gemma and Phi.
- Made OpenCode the model-manager and start-script default, with a pinned,
  checksum-verified Linux/Windows x64 installation below the package directory.
- Added automatic local-provider/context setup, preloaded skill instructions,
  web/terminal/one-shot interfaces, Context7 registration and local Graphify detection.
- Retained explicit Cline setup/launch and the original plain browser/API mode.
- Added offline integration checks and real installed-model client probes.
- Kept native model tool compliance separate from instruction loading; Phi's
  current GGUF template failed the native skill-call probe.

## 64K preferred context — unreleased

- Raised the preferred context to 65,536 tokens, with 32K/16K/8K fallbacks.
- Updated launch messages, model defaults and client-configuration guidance.
- Added regression checks for 64K selection, 32K fallback and cache scaling.
- No cache quantization, concurrency or custom offload algorithm was added.

## Automatic context preflight — unreleased

- Changed catalog preferred contexts from 4K to 32K.
- Added standard-library GGUF metadata reading and model-specific FP16 cache
  estimates, free-RAM/device probes, conservative margins and 16K/8K fallbacks.
- Reported full-GPU, CPU and partial-offload estimates separately; unsupported
  models cannot silently receive a claimed-safe automatic plan.
- Fixed router context overrides and added independent per-model contexts.
- Added `--context-report` (no downloads/model loading/config writes), retained
  explicit `--context` overrides and added offline analytical/regression tests.
- Documented formula sources, safety assumptions, IDE context matching and
  untested Windows hardware/runtime behavior. No driver changes are involved.

## Multi-model beta update — 2026-10-22

- Added selectable, pinned Qwen3.5-4B, Gemma 4 E2B and Phi-4-mini weights.
- Retained Qwen3.8-27B and Qwen3-30B-A3B catalog entries.
- Added a cross-platform terminal menu with explicit download consent, model
  notes, installed status, disk space and hardware cautions.
- Added native browser routing between installed models, with one model loaded
  at a time, offline mode and a project-local cache.
- Added optional rootless, checksum-pinned Linux Vulkan binaries; drivers and
  system libraries are not changed. CPU operation remains available.
- Pinned model sizes/hashes, runtime source commit, GPU archive and portable
  CMake archive. Upstream browser-asset provisioning remains an external dependency.
- Added offline regression tests, reusable real-model examples and Linux CI.
- Kept Windows x64 scripts and syntax checks; real Windows installation and
  runtime validation are explicitly deferred. Windows GPU setup is not provided.
- Kept the historical script names and QWEN_* variables for compatibility.

No autonomous agent framework, model collaboration controller, filesystem
tools or GitHub permissions are enabled by this update.
