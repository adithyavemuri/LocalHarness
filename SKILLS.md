# Universal skills and agent clients

LocalHarness maintains one skill collection for Codex, Claude Code, Gemini CLI,
OpenCode and Cline. Skill export uses Python 3.10+ and the standard library;
Codex/Claude/Gemini/generic export needs no local model server or OpenCode.
OpenCode remains the default managed local-model client, with Cline supported.

## Included skills

| Skill | Purpose | Separate dependency |
| --- | --- | --- |
| `karpathy-guidelines` | Explicit assumptions, small changes and verification | None |
| `graphify` | Architecture and change-impact queries | Graphify and a project graph |
| `context7` | Current library/API documentation | Context7 MCP and network access |
| `ian-xiaohei-illustrations` | Article illustration planning and prompts | Image backend for actual generation |
| `shared-context` | Cross-repository coordination and agent handovers | Linear MCP, or a local handover file |
| `browser-testing` | Browser controls, downloads, rendering and HTML reports | Playwright CLI or MCP and a browser |
| `rtk` | Explicit command-output filtering and usage measurement | Installed RTK executable |
| `code-review` | Source review and CodeRabbit/Greptile finding triage | Optional reviewer service |
| `ui-ux-pro-max` | Shared application design systems, accessibility and scientific dashboards | Python 3; offline catalogs/scripts included |
| `mobbin` | Real interface and flow references for design work | Authorized Mobbin MCP connection |

Most skills are compact integration workflows, not full copies of upstream products.
Sources and dependency boundaries are included in each SKILL.md. Supporting
files, including the illustration licence and handover template, travel with
selected skills. UI UX Pro Max additionally includes its pinned offline runtime,
catalogs and original documentation. Research-writing packs remain future additions;
cmux, REA and OpenWorker are not installed by this implementation.

## Export to your agent

Run from the LocalHarness checkout, using an existing target project:

```bash
python3 -m local_skills --list
python3 -m local_skills --workspace /path/to/project --client codex --dry-run
python3 -m local_skills --workspace /path/to/project --client codex
```

Replace `codex` with `claude`, `gemini`, `cline`, `opencode` or `generic`.
On Windows use `python`. Install a smaller selection with `--skills`:

```bash
python3 -m local_skills --workspace /path/to/project --client claude \
  --skills karpathy-guidelines shared-context browser-testing code-review
```

| Target | Skill directory | Optional MCP configuration (`--tools`) |
| --- | --- | --- |
| Codex | `.agents/skills/` | `.codex/config.toml` |
| Claude Code | `.claude/skills/` | `.mcp.json` |
| Gemini CLI | `.agents/skills/` | `.gemini/settings.json` |
| OpenCode | `.agents/skills/` | `opencode.json` |
| Cline | `.agents/skills/` | `.cline/localharness.mcp.example.json` (manual merge) |
| Generic | `.agents/skills/` | `.localharness/mcp.example.json` (example) |

Every export also includes lightweight `.localharness/skills.md` discovery
instructions and a local ignore rule for handover files. Cline gets its rule
files; OpenCode gets `.opencode/local-models.json`, a local-provider example.
Native clients discover the installed skills and load relevant bodies as needed.
LocalHarness does not change their model providers, credentials or permissions.

Codex project MCP configuration requires a trusted project. Claude Code may
request project-server approval; Gemini CLI requires the workspace to be trusted
for workspace skills. Verify the skill catalog in the chosen client before
relying on it. See [Codex skills](https://learn.chatgpt.com/docs/build-skills),
[Claude Code skills](https://code.claude.com/docs/en/skills) and
[Gemini CLI skills](https://geminicli.com/docs/cli/skills/).

The installer checks the complete plan before copying anything. Different
existing files, parent-file conflicts and symlinked destinations are rejected;
identical files are retained. For an existing native configuration, export to a
clean temporary project and merge the desired entries manually. No global
settings, AGENTS.md, CLAUDE.md or GEMINI.md files are overwritten. Selection adds
skills; it does not delete previously installed skills. Managed model launches
reuse an existing LocalHarness skill selection instead of expanding it.

## Optional Linear and Playwright connections

```bash
python3 -m local_skills --workspace /path/to/project --client codex \
  --tools linear playwright --reviewer coderabbit --dry-run
```

Remove `--dry-run` to write the configuration. `--tools` accepts `linear`,
`playwright`, `context7` and `mobbin`; it registers only the selected entries. The generated
files do not include credentials or automatic tool approval. Cline and generic
outputs are examples, not automatically activated settings.

Linear uses its official remote MCP endpoint. Authenticate separately in each
client that needs access. Clients can then share issue records, decisions and
handover evidence; they do not automatically share full conversation history.
The shared-context skill records repo/branch/commit, ownership, changes,
verification and next steps. Keep scientific assumptions and data contracts
versioned in Git and link them from Linear. Keep private research context in
an authorized private project. Local fallback handovers are ignored by Git and
labelled LOCAL ONLY / NOT SYNCED until actually published.

Playwright MCP is pinned to `@playwright/mcp@0.0.86` (verified in npm on
2026-12-08), launched through `npx`. Export does not install Node, the package or
a browser. The client can fetch the package when starting this explicitly
selected connection; Node 20+ and the required browser must be available.
Transitive npm dependencies are not vendored or fully locked by LocalHarness.
Prefer an already installed Playwright CLI for concise routine interactions;
MCP supports persistent exploratory inspection. The browser-testing skill checks
actual interaction/download evidence and separates WebGL rendering, HTTP health
and scientific validation.

Official references: [Linear MCP](https://linear.app/docs/mcp),
[Playwright MCP](https://github.com/microsoft/playwright-mcp),
[Playwright CLI](https://github.com/microsoft/playwright-cli),
[Codex MCP](https://learn.chatgpt.com/docs/extend/mcp),
[Claude Code MCP](https://code.claude.com/docs/en/mcp-quickstart) and
[Gemini MCP](https://geminicli.com/docs/tools/mcp-server/).

## Combined package interface

Install the UI skills alongside browser verification into the future UI project:

```bash
python3 -m local_skills --workspace /path/to/ui-project --client codex \
  --skills ui-ux-pro-max mobbin browser-testing karpathy-guidelines \
  --tools mobbin playwright
```

Use the corresponding `--client` target for Claude, Gemini, OpenCode or Cline.
Omit `--tools mobbin playwright` for an entirely offline skill export; actual
browser verification still requires a browser runtime. UI search itself needs
only Python 3 and the bundled files, with no npm or model-server dependency.

From an exported Codex/Gemini/OpenCode/Cline UI project, query the catalog:

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py "scientific operations dashboard" --design-system -p "Combined Workspace"
python3 .agents/skills/ui-ux-pro-max/scripts/search.py "keyboard focus" --domain ux -n 3
```

For Claude, use `.claude/skills/` instead. To save a chosen design and token file,
add `--persist --tokens dtcg --output-dir /path/to/ui-project` to the design-system
command. Existing master/page/token files are skipped unless replacement is
explicitly requested through `--force`.

The adapted skill's combined-UI reference covers shared navigation, package
availability, independent backend environments, preflight/job/result stages,
truthful progress, retained logs, downloads and scientific plot semantics.
It preserves existing UI/stack decisions rather than selecting a framework.
This adds skills for designing the interface; it does not build or launch a
combined application.

The vendored [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
runtime is pinned to commit `95b29e8302d486bb41278b3e0d3602637d7e059a` (2026-12-10).
Its approximately 3.5 MB of scripts/catalogs include the MIT licence and original
data-provenance/licence metadata. `UPSTREAM.json` records per-file SHA-256 values;
the LocalHarness entrypoint and combined-UI reference are adaptations. Upstream
installers and tests are not included. Design catalog results remain advisory
and do not establish accessibility or scientific correctness.

`--tools mobbin` exports the official remote endpoint for the selected client.
Authorize your own Mobbin account through that client's OAuth flow; export does
not authenticate or query the service. The Mobbin skill scopes reference searches,
cites the screens actually inspected and adapts patterns to the chosen UI.
Without a connection, it uses existing project/user-supplied references and
reports the missing search. Context7 had no matching Mobbin documentation;
the endpoint/transport were checked against the
[official repository](https://github.com/mobbin/mobbin-mcp-server).

## Reviewer pilot and RTK

`--reviewer coderabbit` copies `.coderabbit.yaml` into the target project.
Enroll the CodeRabbit GitHub App for the chosen repository separately. The
configuration enables the pilot for PRs labelled `review-ready`, with automatic
approval disabled. Existing reviewer configuration is preserved by refusing a
conflicting overwrite. Export alone does not run a review or enroll an app.

The code-review skill also works without a service and can triage Greptile
findings when that service is already connected. It asks for evidence, checks
current commits and distinguishes software regressions from physical validation.
Compare true defects, false positives, missed defects and review time before
choosing a service. See [CodeRabbit configuration](https://docs.coderabbit.ai/reference/configuration).

RTK is optional and is not downloaded by setup. Install the intended edition
from [RTK's official project](https://github.com/rtk-ai/rtk); check its licence
before redistribution. From the LocalHarness checkout:

```bash
python3 -m local_skills.rtk --cwd /path/to/project -- git status --short
python3 -m local_skills.rtk --cwd /path/to/project -- git diff --stat
python3 -m local_skills.rtk --cwd /path/to/project --raw -- git diff
```

This explicit wrapper filters Git status/diff/log/show through an installed
`rtk`, preserves argument boundaries and child exit status, and provides
`--raw` for unfiltered execution. It does not install global hooks, modify agent
permission rules or proxy model traffic. Missing RTK causes an explicit error,
not a silent fallback. Keep solver/compiler evidence and machine-parsed output
raw. RTK's command-output estimates are not equivalent to whole-session token
or cost savings; benchmark representative work before claiming an improvement.

## Managed local models with OpenCode or Cline

```bash
python3 manage_models.py --start qwen3.5-4b --workspace /path/to/project
python3 manage_models.py --start gemma4-e2b --workspace /path/to/project --interface terminal
python3 manage_models.py --start phi4-mini --workspace /path/to/project --prompt "Review README"
python3 manage_models.py --start qwen3.8-27b --client cline --workspace /path/to/project
```

OpenCode setup installs a pinned binary locally when missing and starts the
selected inference server. Choose the intended project in its web interface.
The launcher supplies local provider/model/context settings, a lightweight
routing instruction file and native skill discovery. Bodies are loaded on
demand rather than all being preloaded. The owned server stops when OpenCode
exits or the launcher receives Ctrl+C. `--browser` uses installed-model routing
with one model loaded at a time.

OpenCode 1.19.5 pins are in [integrations/opencode-release.json](integrations/opencode-release.json).
Archives are under `downloads/`; binaries and child client state are under
`runtime/opencode/`. First installation/bootstrap requires network access.
There is no global npm/Node installation, shell-profile edit or root operation.
Managed configuration restricts inference to the local provider. Selected
project MCP connections merge with it; Context7 remains registered by the
managed launcher. Graphify is auto-connected only with `graphify-mcp` on PATH
and this project's `graphify-out/graph.json`; graph creation is separate.

Cline launches the inference server and prepares workspace skills/rules; use
the IDE panel and [Cline setup guide](integrations/cline/README.md) for provider
settings and MCP connections. It does not launch OpenCode. The two integrations
can coexist. Linux/Windows start scripts default to OpenCode; low-level
`run_server.py` defaults to server-only. For plain chat use the manager's
`--client browser` or `start_localharness.sh --client server`.

Loading a skill is not evidence that its tools ran. Model compliance and native
tool execution need separate verification. Phi's earlier native tool-call probe
failed with its current GGUF template. An image backend is still required for
actual illustrations. The plain llama.cpp browser remains chat-only.

## Verification and limits

```bash
python3 -m unittest discover -s tests -v
python3 examples/smoke_test_opencode.py --backend vulkan
```

Offline tests cover native export paths, selected resources, whole-plan conflict
checks, client transports, dry runs, retained client support and RTK argument/
exit handling. They do not authenticate services or establish model quality.

On 2026-12-08 the installed OpenCode 1.19.5 debug commands discovered all eight
bundled skills in a clean exported workspace and verified merged project MCP
settings with a single lightweight routing instruction file. Native Codex,
Claude and Gemini exports follow their documented formats; authenticated
end-to-end sessions have not been tested. RTK savings and CodeRabbit/Linear/
Playwright live workflows remain unbenchmarked.

On 2026-12-10 all ten skills were discovered by the pinned OpenCode client and
the optional Mobbin configuration merged correctly. Offline UI search ran from
each client export; design-system/token generation and preservation of existing
design files were checked. These checks do not establish live Mobbin access or
validate a built combined UI.

The optional installed-model smoke test now checks skill-catalog visibility
and server cleanup; results go to `logs/opencode-catalog-smoke-test.json`.
Identifying names does not prove a skill body or external tool was used. Earlier
2026-11-05 checks delivered the original four preloaded instructions to Qwen,
Gemma and Phi and checked web HTTP/configuration. Those historical checks do
not validate the new on-demand workflows. Windows runtime validation remains
deferred. Native API tool probes remain in `examples/smoke_test_skills.py` and
`examples/smoke_test_router.py --skills`; actual tool events are required to pass.
