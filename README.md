# LocalHarness

[![checks](https://github.com/adithyavemuri/LocalHarness/actions/workflows/checks.yml/badge.svg)](https://github.com/adithyavemuri/LocalHarness/actions/workflows/checks.yml)

**Beta:** Linux operation is locally verified. Windows x64 compatibility is
implemented, but installation, model loading and browser switching have not
been validated end to end on Windows. See [support status](SUPPORT.md).

LocalHarness is a portable collection of **14 agent skills**, shared project
guidelines and project tool setup for **Codex, Claude Code, Gemini CLI,
OpenCode and Cline**. It works with your existing agent; a local model is optional.
Agents and authorized subagents receive guidance for scoped changes, dependency
inspection, verification and keeping README/setup documentation current.

## All included skills

| Skill | What it provides | Runtime/service boundary |
| --- | --- | --- |
| `karpathy-guidelines` | Explicit assumptions, small changes, tests and documentation updates | Instructions |
| `graphify` | Project architecture, dependencies and change-impact queries | Normal setup installs pinned Graphify/MCP and builds a local code graph |
| `context7` | Current library/API documentation | Normal setup registers remote MCP; network/client approval required |
| `untangle-codebase` | Coupling assessment and refactoring within the agreed scope | Adapted workflow; pinned original and licence included |
| `skill-creator` | Create, maintain and validate reusable agent skills | Pinned upstream Python helpers/references; helpers need PyYAML |
| `ian-xiaohei-illustrations` | Illustration planning, style and prompts | Actual generation requires an image backend |
| `shared-context` | Decisions, ownership and agent handovers across repos | Optional Linear; local fallback is not synchronized |
| `browser-testing` | Verify interactions, downloads and rendering | Separate browser/Playwright runtime |
| `rtk` | Explicit command-output filtering and usage measurement | Separate RTK executable |
| `code-review` | Evidence-backed review and finding triage | Optional CodeRabbit/Greptile service |
| `ui-ux-pro-max` | Design systems, accessibility and scientific interface guidance | Pinned offline search scripts/catalogs included |
| `mobbin` | Real interface and flow references | Optional authorized Mobbin MCP |
| `paper-orchestra` | Research manuscript/evidence workflow for Google Research PaperOrchestra | Integration instructions; Google's engine and API services are separate |
| `openworker-harness-builder` | Build applications with the OpenWorker harness SDK | Pinned official skill, references and examples; SDK/runtime are separate |

## Set up your existing agent

From this checkout, choose the project your agent actually opens:

```bash
python3 -m local_skills --workspace /path/to/project --client claude --dry-run
python3 -m local_skills --workspace /path/to/project --client claude
# Opt out of any skills (also removes their previous exported copies):
python3 -m local_skills --workspace /path/to/project --client claude \
  --exclude-skills paper-orchestra openworker-harness-builder mobbin
# Or install only the skills you choose:
python3 -m local_skills --workspace /path/to/project --client claude \
  --skills karpathy-guidelines graphify context7 untangle-codebase
# Export instructions without downloads, graph creation or automatic core MCP setup:
python3 -m local_skills --workspace /path/to/project --client claude --offline
```

Replace `claude` with `codex`, `gemini`, `opencode`, `cline` or `generic`.
All skills are selected by default. `--skills` is an allowlist; `--exclude-skills`
is an opt-out list. Neither installs the external PaperOrchestra/OpenWorker engines.
Opt-outs are remembered for later setup runs in this project. To re-enable a
skill, include it explicitly in `--skills`; other installed skills are retained.
Normal setup automatically prepares Graphify and Context7 only when their skills
are selected. Context7 uses a hosted endpoint, so it needs no local download.
Claude receives `.claude/skills/`, project `.mcp.json` and a shared-policy import
in `CLAUDE.md`. Restart Claude and approve its project servers; use `/mcp` to
inspect connections. Cline/generic MCP files require manual activation.

For an older export, add `--update`: changed bundled files are backed up under
`.localharness/backups/`. Existing instruction text and unrelated JSON settings
are retained. Conflicting server definitions, arbitrary Codex TOML and symlinked
destinations require manual resolution. Opting out of Graphify/Context7 also
removes their project MCP entries; it does not uninstall runtimes or affect
global client settings. See [the full setup and verification guide](SKILLS.md).

## Optional local models

The optional local inference workflow builds a pinned `llama.cpp` runtime,
downloads a selected GGUF, and starts **OpenCode by default** with the same skills.
**Qwen3.5-4B Q4_K_M is the default model.** Cline remains supported.
Linux and Windows x64 use the same model catalog and Python launcher.
Runtime/download/client state remains inside this folder; skills are copied
into the project you select. No root access is used.

Use `--client cline` with the model manager for the Cline IDE workflow, or
`--client browser` for the previous plain llama.cpp chat. See [skills and client setup](SKILLS.md).

Already have models installed? Use `./start_localharness.sh --router --thinking off`
to switch between them in the browser without restarting the server.

## Quick start

Clone the repository. Python 3.10+ is required. The model manager and offline
skill export use the standard library. Automatic Graphify setup creates its own
environment and installs dependencies there. This is a scripts-based GitHub
project, not a PyPI package.

```bash
git clone https://github.com/adithyavemuri/LocalHarness.git
cd LocalHarness
python3 manage_models.py
```

Windows, from Developer PowerShell for Visual Studio 2022:

```powershell
git clone https://github.com/adithyavemuri/LocalHarness.git
cd LocalHarness
python manage_models.py
```

The menu shows model download sizes, installed status, free disk space and
model-specific cautions. Choose a number, then install or launch it. Missing
weights require confirmation; nothing downloads just by opening the menu.
After installing models, choose **B** for browser model switching.
Launching also installs a pinned OpenCode binary when missing. Its first
bootstrap needs network access; merely opening the menu downloads nothing.

First-time compilation needs Git, a C++ compiler and build tools on Linux, or
Visual Studio C++/CMake tools on Windows. The menu does not install those system
prerequisites. See [Windows setup](WINDOWS_GUIDE.md) and
[troubleshooting](TROUBLESHOOTING.md).

Non-interactive examples (use `python` instead of `python3` on Windows):

```bash
python3 manage_models.py --list
python3 manage_models.py --install gemma4-e2b
python3 manage_models.py --install phi4-mini --dry-run
python3 manage_models.py --start phi4-mini
python3 manage_models.py --browser
python3 manage_models.py --start gemma4-e2b --workspace /path/to/project
python3 manage_models.py --start qwen3.5-4b --client cline --workspace /path/to/project
```

`--yes` confirms an explicitly selected model download for automation. The
`start_localharness.sh` / `start_localharness.ps1` entry points also set up and launch OpenCode.

## Choose a model

`models.json` is the readable, shared catalog. It pins each download revision,
file size and SHA-256, and the runtime source revision/commit. Read
[model licenses](MODEL_LICENSES.md) before using or redistributing weights.

| Preset | Model | Weight download |
| --- | --- | --- |
| `qwen3.5-4b` (default) | Qwen3.5-4B, Q4_K_M from Unsloth | 2.74 GB |
| `gemma4-e2b` | Google Gemma 4 E2B IT, Q4_0 from ggml-org | 2.84 GB |
| `phi4-mini` | Microsoft Phi-4-mini-instruct, Q4_K_M from Unsloth | 2.49 GB |
| `qwen3.8-27b` | Qwen3.8-27B, dense, Q4_K_M from ggml-org | 18.97 GB |
| `qwen3-30b-a3b` | Previous Qwen3-30B-A3B MoE, Q4_K_M from Qwen | 18.56 GB |

Only the selected model is downloaded. Preset availability does not mean its
weights are installed. Neither setup nor the launcher deletes other weights.

Use `LocalHarness/` as the checkout folder and `setup_localharness.*` /
`start_localharness.*` as the script names. Older interfaces are listed in
[compatibility notes](COMPATIBILITY.md); normal examples use the current names.
GGUF conversions are published by the organizations listed above, not necessarily
the original model developers. Model licenses are separate from this launcher's
license. Gemma and Phi presets enable text chat only; no vision/audio projector
is downloaded. Agent tools belong to the selected client and use its permissions.

```bash
# Explicitly add another model without rebuilding the existing runtime:
./setup_localharness.sh --model gemma4-e2b --model-only
./setup_localharness.sh --model phi4-mini --model-only
# Then restart router mode to show all complete installed models:
./start_localharness.sh --router --thinking off
```

### Switch models inside the browser

The following commands use the retained plain llama.cpp browser. Stop the
current single-model server with Ctrl+C, then start router mode:

```bash
./start_localharness.sh --client server --router --thinking off
```

Windows: `.\start_localharness.ps1 -Client browser -Router -Thinking off`.

By default OpenCode opens with the configured local models. To use the previous
plain browser selector, add `--client server` to `start_localharness.sh`, then
open `http://127.0.0.1:8080`, start a chat and choose a model from the browser's
model selector. Only complete, installed catalog weights are listed. The default
model loads first; choosing another model for a request unloads the previous
one. Only **one model instance** is allowed at a time, to limit RAM/VRAM usage.
The same browser URL stays open. Allow time for weight loading; switching to a
27B model will not make it as fast as the 4B model.

Router mode is offline: it does not download missing weights. To add the missing
30B preset, explicitly download it, then restart the router to refresh its list:

```bash
./setup_localharness.sh --model qwen3-30b-a3b --model-only
./start_localharness.sh --client server --router --thinking off
```

Use `--router --preset qwen3.8-27b` to change the initially loaded model, or
`--router --backend cpu` to use CPU. Without `--router`, the original single-model
commands below still work. Router mode uses the native llama.cpp web UI and
model manager, not a separate web application. Each model has its own runtime
context: chat text may be sent by the browser, but internal model state/KV cache
is not transferred. Start a new chat for clean model comparisons.

```bash
python3 run_server.py --list-models
./setup_localharness.sh --model qwen3.5-4b
./start_localharness.sh --preset qwen3.5-4b --thinking off

# To switch: Ctrl+C, then start the other preset. Installed weights are reused.
./start_localharness.sh --preset qwen3.8-27b --thinking off
```

Windows equivalents:

```powershell
python .\run_server.py --list-models
.\setup_localharness.ps1 -ModelPreset qwen3.5-4b
.\start_localharness.ps1 -ModelPreset qwen3.5-4b
```

The start scripts rebuild a missing or outdated runtime and download missing
selected weights. A partial `.part` download is never treated as an installed
model. Setup checks size, GGUF header and the full SHA-256 before renaming it.
An existing final file is verified and reused; an invalid one is not overwritten.

Run the explicit preflight first when diagnosing a new machine:

```bash
./setup_localharness.sh --preflight
```

```powershell
.\setup_localharness.ps1 -Preflight
```

See [WINDOWS_GUIDE.md](WINDOWS_GUIDE.md) for Windows prerequisites and
[BROWSER_GUIDE.md](BROWSER_GUIDE.md) for daily operation.

## How it works

1. Checks the platform-specific Git, CMake, compiler, download, and archive
   prerequisites.
2. Uses host CMake. Linux x86-64 can bootstrap portable CMake locally when it
   is missing; Windows uses Visual Studio's CMake/MSVC environment.
3. Clones a pinned `llama.cpp` revision into `build/`.
4. Compiles CPU versions of `llama-server` and `llama-cli` locally.
5. Downloads the selected, revision-pinned GGUF into `models/` and checks SHA-256.
6. Leaves all generated files under `LocalHarness/`.

The browser selector routes each request to one selected model. It does not
make the models collaborate, merge their weights, or make them validate each
other automatically. A separate controller can call `/v1/chat/completions`
sequentially, passing a draft from one model as input to another. That adds
loading/inference time and can propagate errors; agreement is not proof.

The neural-network model itself is already trained; it is downloaded, not
compiled. `llama.cpp` is the inference program that is compiled.

## Hardware and storage warning

The default model download is approximately 2.74 GB. Allow additional space
for the `llama.cpp` source and build directory. CPU inference works but can be
slow. Up to eight CPU threads are used by default; adjust `--threads` to measure
what works best on your machine. Qwen3.8-27B is dense and can be considerably slower than the old
MoE; model parameter count alone does not predict speed. Enough RAM to load
weights does not guarantee a fast response. Context/cache and runtime buffers
need additional memory. The preferred default is **65,536 context tokens** with
one slot. Startup estimates memory from the actual GGUF metadata and available
RAM/selected GPU memory, falling back to 32K, 16K or 8K when appropriate. A partial
GPU-offload estimate is clearly distinguished from a full GPU fit; this is not
an allocation guarantee. See [context sizing](CONTEXT_SIZING.md).

```bash
# Read-only estimate for installed models; no downloads or model loading:
python3 run_server.py --router --context-report

# Automatic sizing is enabled when --context is omitted:
./start_localharness.sh --router --thinking off

# An explicit value bypasses automatic sizing (you accept memory-fit risk):
./start_localharness.sh --router --context 65536 --thinking off
```

In router mode each model may receive a different context. Match a connected
IDE's context setting to that model's startup report; changing an IDE YAML
does not resize an already-running server. Stop the old server first.

## Linux installation

```bash
cd LocalHarness
./setup_localharness.sh --preflight
./setup_localharness.sh
```

Build only the runtime or download only the model:

```bash
./setup_localharness.sh --runtime-only
./setup_localharness.sh --model-only
```

The download is resumable. The script never invokes a system package manager.
If a required host command is missing, it stops and reports it.

## Run and use in a browser

```bash
python3 run_server.py
```

Wait until the terminal reports that the model is loaded, then open:

```text
http://127.0.0.1:8080
```

`llama-server` supplies its own browser chat interface. Keep the terminal open.
Press `Ctrl+C` to stop it.

For a short operator-oriented version, see `BROWSER_GUIDE.md`.

The [shared skills guide](SKILLS.md) covers the full catalog above, native
client setup, opt-outs and optional service connections. Set up tools explicitly
with `python3 -m local_skills --workspace /path/to/project --client CLIENT`;
low-level model launches reuse installed skills without bootstrapping Graphify.
[Cline setup](integrations/cline/README.md) remains available. OpenCode supplies
the default local agent browser; the underlying llama.cpp browser is text chat.
Authentication, tool approval and service enrollment remain client-controlled.

To open the browser automatically:

```bash
python3 run_server.py --open-browser
```

To inspect the command without starting the model:

```bash
python3 run_server.py --dry-run
```

## Useful options

```bash
python3 run_server.py --threads 16 --context 8192 --port 8080

# Direct answers rather than lengthy reasoning (model/template dependent)
python3 run_server.py --thinking off --threads 8

# A different existing compatible GGUF; no automatic download for this path
python3 run_server.py --model /path/to/model.gguf
```

## Optional rootless GPU acceleration (Linux x86-64)

An existing compatible Vulkan GPU driver/loader is required. No SDK,
administrator privileges or system package installation is needed. The installer
does not install, replace or upgrade drivers or system libraries:

```bash
python3 setup_gpu.py
./start_localharness.sh --preset qwen3.5-4b --backend vulkan --thinking off
```

This downloads approximately 30 MB of official Vulkan binaries/libraries,
pins the release and archive SHA-256, checks the runtime commit and
GPU visibility, and installs under `runtime/vulkan/`. The locally compiled CPU
runtime is kept. These optional GPU binaries are downloaded, not compiled here.
Platform/driver compatibility is checked before the installation is accepted.
On hybrid laptops the installer prefers an NVIDIA device over integrated Intel
graphics. Use `--device Vulkan0` (or another name reported by `--list-devices`
on the runtime) to override the saved choice. Device numbering is machine-specific;
the saved choice may need updating after hardware changes.

`--backend auto` (default) uses this installed Vulkan runtime, otherwise CPU.
Use `--backend cpu` to force CPU or `--backend vulkan` to require Vulkan. Vulkan uses
automatic layer fitting unless `--gpu-layers N` is supplied; fit/speed depends
on free VRAM, model and context. Windows setup still builds CPU-only.

Single-model mode switches with a stop/start. Router mode switches in the browser
without restarting the main server, but still unloads/reloads model weights.
Neither mode is an instant hot swap or transfers internal model state. No weight
download or recompilation is needed to switch between already installed presets.
For an editable, short example, see [examples/chat.sh](examples/chat.sh).

`--thinking auto` preserves the model's default, `on` enables thinking, and
`off` requests direct answers through llama.cpp's `--reasoning` option. This is not
a guarantee about answer length or correctness. Vision input is not configured:
it needs a matching projector plus explicit launcher/runtime support. This
upgrade is tested as text chat, not image/video understanding.

Advanced overrides remain available: `QWEN_MODEL_PRESET`, `LLAMA_CPP_REF`, and a
custom pair `QWEN_MODEL_FILE`/`QWEN_MODEL_URL`. For custom downloads, provide
`QWEN_MODEL_SHA256` and `QWEN_MODEL_SIZE` too; without them setup warns that
integrity verification is weaker. Explicit `--preset` overrides the preset
environment variable. Compatibility of arbitrary models/runtime overrides is
the user's responsibility.

## Security boundary

The launcher binds to `127.0.0.1`, so it is available only on this computer. Do
not change the host to `0.0.0.0` unless you understand the network exposure and
add appropriate authentication. The inference server's own filesystem tools stay
disabled. OpenCode and Cline provide agent tools under their own permissions.

The launcher explicitly disables the runtime's agent mode and UI MCP proxy,
and restricts browser CORS origins to localhost. These are not authentication
or an OS sandbox: do not expose this server as a public service.

See `LIMITATIONS.md` for the complete supported boundary.

## Repository contents

- `setup_localharness.sh`: Linux setup
- `manage_models.py`: cross-platform model menu and install/start commands
- `setup_localharness.ps1`: Windows x64 setup
- `start_localharness.sh`: one-command Linux setup/start
- `start_localharness.ps1`: one-command Windows setup/start
- `start_qwen.*` / `setup_qwen.*`: compatibility wrappers for existing workflows
- `run_server.py`: cross-platform server launcher
- `setup_gpu.py`: optional, checksum-pinned Linux Vulkan runtime installer
- `setup_opencode.py` / `opencode_client.py`: pinned OpenCode setup and managed launch
- `local_skills/` / `SKILLS.md`: shared instruction module and client workflows
- `setup_cline.py`: retained Cline workspace setup
- `models.json` / `model_config.py`: shared model pins, selection and verification
- `model_router.py`: installed-only, offline browser routing configuration
- `tests/test_local_qwen.py`: offline configuration and launcher regression tests
- `BROWSER_GUIDE.md`: normal browser use
- `WINDOWS_GUIDE.md`: Windows prerequisites and setup
- `LIMITATIONS.md`: honest support boundary
- `MODEL_GUIDE.md`: choosing models, custom GGUFs and extending the catalog
- `MODEL_LICENSES.md`: model/runtime licenses and upstream sources
- `SUPPORT.md` / `TROUBLESHOOTING.md`: platform status and actionable errors
- `RELEASE_CHECKLIST.md`: checks before publishing

The ignored `models/`, `runtime/`, `downloads/`, and `build/` directories are
created locally and must not be uploaded to GitHub.
This repo's own generated native-client skill copies, MCP settings and
`.localharness/` state are ignored too; the canonical skill bundle is tracked.

## Upstream sources

- llama.cpp: https://github.com/ggml-org/llama.cpp
- Default original model: https://huggingface.co/Qwen/Qwen3.5-4B
- Default GGUF (third-party conversion): https://huggingface.co/unsloth/Qwen3.5-4B-GGUF
- Large-model GGUF: https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF
- Gemma original: https://huggingface.co/google/gemma-4-E2B-it
- Gemma GGUF: https://huggingface.co/ggml-org/gemma-4-E2B-it-GGUF
- Phi original: https://huggingface.co/microsoft/Phi-4-mini-instruct
- Phi GGUF: https://huggingface.co/unsloth/Phi-4-mini-instruct-GGUF
- Legacy GGUF: https://huggingface.co/Qwen/Qwen3-30B-A3B-GGUF
- Skill sources, pinned resources and external runtimes: [SKILLS.md](SKILLS.md)

## Offline tests

```bash
python3 -m unittest discover -s tests -v
```

These do not download/load models or prove response quality. A real model-load
and HTTP generation check is separate:

```bash
python3 examples/smoke_test.py --preset qwen3.5-4b --backend cpu
python3 examples/smoke_test.py --preset qwen3.5-4b --backend vulkan --benchmark

# Requires both the 4B and 27B weights already installed; no downloads
python3 examples/smoke_test_router.py --backend vulkan
```

Results and server logs are saved in `logs/`, separately for each model/backend.
The optional benchmark records a longer reply and server timing fields; exact
two-word replies alone are not a sustained speed benchmark.

The benchmark is not a code-quality test: generated explanations/code can contain
errors even when installation checks pass. Review and test real coding changes.

It starts a temporary CPU server on localhost, checks the browser HTML, requests
two short replies, saves logs/JSON under `logs/`, and stops its own server. This
is not an interactive browser test or a scientific accuracy benchmark.
Windows end-to-end verification must be
performed on a Windows x64 machine; Linux tests do not certify Windows builds.

## License

The setup and launcher code in this repository is released under the
[MIT License](LICENSE). Downloaded models and llama.cpp remain subject to their
respective upstream licenses.
Vendored skills retain their own licences: skill-creator is Apache-2.0;
UI UX Pro Max, untangle-codebase and the OpenWorker builder resources are MIT.
Their source revisions and file hashes are included beside each skill.
