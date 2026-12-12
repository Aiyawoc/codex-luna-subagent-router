# Agent Router

[简体中文](README.md) | **English**

Agent Router selects a cost-effective Codex Worker for each subtask. Your Lead keeps final decisions and verification. Independent tasks can run concurrently.

| Version | Choose this for | Setup |
|---|---|---|
| **[v2.9.5-rc.4 prerelease](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5-rc.4)** | GPT-6.3 Astra, per-model context budgets and lightweight delegation statistics | [Copy the installation prompt](#installation-prompt) · [Manual installation](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/README.en.md#manual-installation) |
| **[v2.9.3 stable](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3)** | The stable code on `main` | [Stable installation prompt](#quick-start) · [Changelog](CHANGELOG.md) |

## GPT-6.3 Astra prerelease

RC.4 updates `astra_high`, `astra_xhigh` and `astra_max` to `gpt-6.3-astra`. All 13 role names, the Lead, routing mode, concurrency limit and accounting choices carry over. Adaptive routing uses Luna, Sol and Astra, with Terra max available for eligible tasks. Using Astra 6.3 with ChatGPT sign-in in Codex CLI requires CLI 0.177.1 or later. Actual model and effort availability depends on the client and account.

### Installation prompt

Copy this entire block into local Codex for either a new installation or an upgrade.

```text
Install or upgrade Agent Router ($codex-luna-subagent-router) to the specific prerelease v2.9.5-rc.4.
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5-rc.4

1. Identify the OS, native CPU architecture and target scope. Download the matching router-2.9.5-rc.4-<platform> complete archive and its .sha256 file. Verify the filename and SHA-256 before extracting to a separate directory. Avoid latest, source archives and plugin bundles. If a plugin owns the scope, follow this release's plugin migration guide and avoid a second installation.
2. Run doctor --verify and inspect_guided_install --json with the new package's bin/router (bin\router.cmd on Windows). Add --project-root <path> to the inventory for a project install. Stop before writing if verification fails or configuration is corrupt.
3. For a new installation use fresh. If already installed, ask me to choose upgrade or fresh before replacement unless I already specified it. Use install --global or install --project <path> with the selected --install-mode.
4. Follow references/codex-guided-install.md in the bundle. On upgrade preserve explicit settings including disabled options, custom profiles, hooks and ledgers. Ask only about pending choices. For fresh setup explain and confirm delegation permission, routing mode, concurrency, outcome calibration, token accounting and summaries, Default structured questions and the optional decision provider, in that order. Keep historical data. Do not grant trust, request secrets or make paid calls.
5. From the installed path verify VERSION, doctor --verify, inspect_guided_install --install-mode upgrade --json and route_advisor context. Check all 13 managed profiles, including astra_high, astra_xhigh and astra_max on gpt-6.3-astra. Check budgets using the confirmed billing mode or --billing auto if unknown. Leave the Lead and global context window unchanged.
6. Report the version, path, preserved settings, per-model input budgets and pending steps. Report local checks and actual account availability separately. Flag anything unverified.
```

### RC.4 downloads and budgets

| OS | CPU | Complete package | Checksum |
|---|---|---|---|
| macOS | Apple Silicon | [router-2.9.5-rc.4-macos-arm64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-arm64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-arm64.tar.gz.sha256) |
| macOS | Intel | [router-2.9.5-rc.4-macos-x64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-x64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-x64.tar.gz.sha256) |
| Windows | x64 | [router-2.9.5-rc.4-windows-x64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-x64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-x64.zip.sha256) |
| Windows | ARM64 | [router-2.9.5-rc.4-windows-arm64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-arm64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-arm64.zip.sha256) |

[Checksums](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/SHA256SUMS) · [Plugin installation and migration](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/skills/codex-luna-subagent-router/references/plugin-install.md) · [Full RC.4 README](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/README.en.md) · [Release notes and examples](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/docs/v2.9.5-rc.4-release-notes.md)

All values are in tokens. Router starts with 90% of the model's default window. API Standard pricing moves the whole request to long-context rates above 272,000 input tokens. For API keys and unknown billing, Router also leaves 16,000 tokens of headroom below that threshold and caps the budget at 256,000.

| Worker model | Codex default | Codex maximum | ChatGPT sign-in budget | API key or unknown budget |
|---|---:|---:|---:|---:|
| `gpt-6-luna` | 272,000 | 872,000 | 244,800 | 244,800 |
| `gpt-6.1-terra` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.2-sol` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.3-astra` | 272,000 | 872,000 | 244,800 | 244,800 |

Use `bin/router route_advisor context` to see local budgets. Pass `--billing chatgpt` or `--billing api_key` when confirmed, or `--billing auto` if unknown. The planner checks estimated input per request and splits batches or flags oversized tasks. Budgets leave global settings unchanged and cannot guarantee actual charges. ChatGPT usage follows plan and credit rules.

## Stable v2.9.3

The features, commands and installation steps below apply to stable. For Astra 6.3 use the [RC.4 prompt](#installation-prompt) above.

**v2.9.3 Stable hotfix** corrects a macOS Keychain SIGSEGV on reading/updating an existing API credential. It retains the v2.9.2 Decisions API Shadow, seven-question onboarding and v2.9.1 reliability improvements without changing actual Worker routing. See [hotfix notes](docs/v2.9.3-release-notes.md) and [acceptance boundary](docs/v2.9.3-stable-acceptance.md).

> **End users should download the complete package matching their OS and CPU from the Release page.** GitHub's automatic `Source code.zip/.tar.gz` archives do not contain the private Python runtime. v2.9.3 complete packages include pinned CPython 3.13.15 and do not depend on system Python, pip, uv, or PATH.
>
> v2.9.3 keeps Host capabilities, structured events, PTC and benchmark evidence conservative: capabilities without real evidence for the exact Host/version remain `unknown`, PTC falls back to native/direct tools, and this release makes no comparative quality, Token, latency or cost claim versus Host default.

[Capabilities](#capabilities) · [Quick start](#quick-start) · [Using it in Codex](#using-it-in-codex) · [Data brief](#data-brief) · [Configuration](#configuration) · [Common commands](#common-commands) · [Using with @Visualize](#using-with-visualize) · [Security and privacy](#security-and-privacy) · [Documentation](#documentation)

## Native plugin distribution (2.9.0)

Each Release includes the existing `router-*` complete packages plus platform-matched `router-plugin-*` local marketplace packages. The same Core, profiles, private Python and historical ledger semantics are shared. Installing a plugin grants neither routing permission nor hook trust and does not enable collection by itself.

Read [plugin installation, migration and rollback](skills/codex-luna-subagent-router/references/plugin-install.md). `plugin_control inspect` is read-only; activation needs explicit mode/setup/native-install/quiescence review. Packaging and synthetic hook smoke are release-gated. **Actual Desktop marketplace loading, enablement and trust still require field acceptance.** Keep using the complete package when migration is unnecessary.

## Capabilities

| Capability | Purpose |
|---|---|
| **Cost-first routing** | Keep the current Lead unchanged and choose the cheapest sufficient Worker model and reasoning effort for delegable work. |
| **Whole-workload planning** | Evaluate multiple delegable tasks together; run independent work concurrently and serialize dependencies or write conflicts. |
| **Three model tiers** | `adaptive` mode can move across Luna → Sol → Astra when more capability is needed; v2.8 uses `gpt-6-luna → gpt-6.1-sol → gpt-6-astra` for new automatic Workers. |
| **Worker reuse** | Reuse a completed Worker when the workstream matches, context is still valuable, and the route remains sufficient. |
| **Evidence reuse** | Pass still-valid confirmed facts, evidence locations, and completed exploration to Workers so fresh Workers do not repeat sufficient discovery. |
| **Verified-outcome calibration** | Optionally use local verified results to adjust later routing conservatively. |
| **Token accounting** | Optionally track total, input, cached input, output, and completeness for main/child Agents. |
| **Data brief** | `router report` renders a fixed statistics panel and saves Markdown, JSON, and CSV. |
| **Unified diagnostics** | `router diagnostics --json` reads package/config/hooks/ledger/plugin/Native Shadow status without refreshing transcripts or changing Host trust. |
| **Fixed-workload evaluation** | `router benchmark_store` records success, Token, latency, tools/Workers/retries, and evidence-backed cost for Host default / Luna-only / Adaptive; review only, never automatic routing. |
| **Portable Python** | macOS and Windows complete packages carry pinned CPython 3.13.15. |

### Routing modes

| Mode | Automatic Workers | Best fit |
|---|---|---|
| **`luna_only`** | Automatic Workers use Luna only; work that is not suitable for Luna stays with the current Lead. | The simplest, most predictable automatic-Worker cost boundary. |
| **`adaptive`** | Choose the cheapest sufficient route across Luna → Sol → Astra. | Balance cost, difficult-task reliability, and independent review. |

Typical routing intent:

- **Luna:** clear, local, verifiable work with low failure cost;
- **Sol:** ambiguous debugging, cross-module causality, races, and deeper reasoning;
- **Astra:** expert architecture, high-consequence analysis, and independent review.

The Router does not switch the user's Lead model. It decides whether to delegate and which Worker model/effort to use.

## Quick start

### Stable installation prompt

```text
Install or upgrade Agent Router ($codex-luna-subagent-router) to stable v2.9.3.
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3

Identify the OS, native CPU and scope. Download the matching router-2.9.3-<platform> complete package and its .sha256. Verify the digest and extract separately. Avoid source archives and do not replace an active plugin.
Use the new bin/router (bin\router.cmd on Windows) to run doctor --verify and inspect_guided_install --json before writing anything. Add --project-root <path> for project inventory.
Use fresh for a new installation. For an existing installation ask me to choose upgrade or fresh unless already specified. Use install --global or install --project <path> with the selected --install-mode.
Upgrades preserve explicit settings, disabled options, historical ledgers and custom profiles. Ask only about pending choices. For fresh setup follow references/codex-guided-install.md and explain and confirm delegation permission, routing mode, concurrency, outcome calibration, token accounting and summaries, Default structured questions and the optional decision provider in order. Preserve historical data. Do not grant trust, request secrets or make paid calls.
Verify the installed version, doctor --verify and inspect_guided_install --install-mode upgrade --json from the installed path. Report the path and outstanding items.
```

### 2. Stable manual installation

#### 2.1 Download the correct platform package

From the [v2.9.3 Release](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3), download:

| OS | CPU | Complete package |
|---|---|---|
| macOS | Apple Silicon / ARM64 | `router-2.9.3-macos-arm64.tar.gz` |
| macOS | Intel / x64 | `router-2.9.3-macos-x64.tar.gz` |
| Windows | x64 | `router-2.9.3-windows-x64.zip` |
| Windows | ARM64 | `router-2.9.3-windows-arm64.zip` |

Each complete package has an adjacent `.sha256`, and the Release also contains `SHA256SUMS`.

**There is currently no Linux portable package.** Linux or source development can explicitly use Python >= 3.11; see [portable runtime](skills/codex-luna-subagent-router/references/portable-runtime.md).

#### 2.2 Verify and install

macOS:

```bash
cd /extracted/codex-luna-subagent-router
./bin/router doctor --verify
./bin/router inspect_guided_install --json
# If an older installation is detected, choose explicitly:
bash ./install.sh --global --install-mode upgrade
# Or reinstall the package and re-run the full guided choices:
# bash ./install.sh --global --install-mode fresh
```

Windows:

```powershell
cd C:\extracted\codex-luna-subagent-router
.\bin\router.cmd doctor --verify
.\bin\router.cmd inspect_guided_install --json
# If an older installation is detected, choose upgrade or fresh:
.\bin\router.cmd install --global --install-mode upgrade
```

For a project-local installation, replace `--global` with:

```text
--project <project-path>
```

The installer preserves existing routing settings, explicit `off/false`, outcome/usage ledgers, unmanaged configuration, and unrelated Agent profiles. Installing or migrating hooks still requires normal user confirmation and client trust review.

#### 2.3 Let Codex finish guided setup

After installation, you can simply tell Codex:

```text
Check the Agent Router (`$codex-luna-subagent-router`) installation and complete any remaining guided setup questions.
```

The Router guides delegation authorization, routing mode, concurrency, calibration, and token accounting. Settings that the user explicitly disabled are not silently re-enabled.

#### 2.4 Upgrade behavior

- Complete packages support both fresh installation and upgrades;
- the installer verifies staging before replacement and rolls back on failure;
- always use the actual installation path printed by the installer;
- system Python and PATH are not modified;
- hooks do not download Python or dependencies at runtime.

## Using it in Codex

The main experience is automatic: after installation and delegation authorization, use Codex normally for development, analysis, debugging, or research. The Router decides which bounded subtasks are worth delegating.

To explicitly invoke the Skill in a conversation:

```text
$codex-luna-subagent-router Complete this task using the cost-first routing policy.
```

For workloads with several independent subtasks, the Router evaluates the workload as a group before deciding whether to create multiple Workers concurrently. It does not create Agents merely to fill the concurrency limit.

## Data brief

Since v2.6.2, the Router includes a one-command statistics brief:

```text
$codex-luna-subagent-router Generate a data brief for the current project.
```

Codex runs `router report` and presents the fixed panel directly in chat. The panel always includes:

1. **Core metrics**
2. **Token completeness**
3. **Known usage**
4. **Model usage**
5. **Acceptance results**
6. **Items needing attention**

It also writes:

- `brief.md`: the same template used for the chat panel;
- `data.json`: full nested data with exact token integers;
- `data.csv`: UTF-8 BOM table suitable for Excel, Numbers, pandas, and other analysis tools.

Default report location:

```text
${CODEX_HOME:-$HOME/.codex}/state/codex-luna-subagent-router/reports/
```

`report` **reads saved statistics only and never runs `refresh` automatically**. `partial` / `unavailable` means unknown or incomplete data, not zero.

The command can also be used directly:

```bash
"$ROUTER" report
"$ROUTER" report --project-root /path/to/project
"$ROUTER" report --all-scopes
"$ROUTER" report --output-dir /path/to/export
```

See [v2.6.2 data brief](docs/v2.6.2-report.md) for details.

## Configuration

During first install or upgrade, the Router may ask about:

| Setting | Choices |
|---|---|
| **Structured questions in Default mode** | On / off when supported by the current Codex client. |
| **Standing delegation authorization** | Global / current project / do not install. |
| **Routing mode** | `luna_only` / `adaptive`. |
| **Maximum concurrent SubAgents** | Keep current, recommended value, or another positive integer. |
| **Verified-outcome calibration** | `conservative` / `off`. |
| **Main/child token accounting** | on / off; automatic hooks or manual collection. |

Project configuration overrides global configuration. Missing settings are asked; explicitly disabled settings are not treated as missing.

## Common commands

Use the actual Skill path printed by the installer:

```bash
ROUTER="/actual/install/path/codex-luna-subagent-router/bin/router"
```

Common commands:

```bash
"$ROUTER" doctor --verify
"$ROUTER" inspect_guided_install --json
"$ROUTER" route_advisor stats
"$ROUTER" token_usage stats
"$ROUTER" turn_usage stats
"$ROUTER" report
```

On Windows, use the installed `bin\router.cmd` launcher instead.

Existing `stats` / `preview` / `refresh` commands remain available for inspecting or reviewing historical accounting. `refresh` is explicit; normal `stats` and `report` never scan rollouts behind the user's back.

## Using with @Visualize

If the current ChatGPT client provides `@Visualize`, Agent Router can generate the authoritative structured result first and then hand it to `@Visualize` for interactive presentation. **Agent Router remains the source of truth for routing and accounting; @Visualize only presents the result, does not recompute routes, and must not turn missing data into zero.**

The prompts below can be copied directly.

### 1. Interactive data brief dashboard

```text
$codex-luna-subagent-router Generate a data brief for the current project. Then hand the generated data.json to @Visualize and create an interactive dashboard showing main/SubAgent token share, model and reasoning effort, input/cached input/output, cache hit rate, completeness, and items needing attention. Add filters for model, Agent type, and status. Keep partial / unavailable values unknown instead of treating them as zero.
```

### 2. Token and cache trends

```text
$codex-luna-subagent-router Generate a data brief for the current project. Then hand the generated data.json to @Visualize and create a Token and cache trend view: show input, cached input, output, and cache hit rate by turn; distinguish Lead / SubAgent and model / reasoning effort; highlight high-input low-cache turns, unusual growth, and incomplete turns. Keep missing or unavailable values unknown and do not infer them.
```

### 3. RoutePlan / Worker DAG

```text
$codex-luna-subagent-router Generate a structured RoutePlan / work plan for the current task, planning only and without executing Workers. Then hand that plan to @Visualize and render a Worker DAG showing the Lead, wave, task_id, dependencies, Worker model / reasoning effort, minimum capability, capability gap reason, fresh / reuse status, read/write ownership, and Evidence reuse. Treat the Agent Router RoutePlan as the only routing source of truth; do not recompute routes in @Visualize.
```

### 4. Routing decision explanation

```text
$codex-luna-subagent-router Generate the routing decision and candidate comparison for the current task, including lead_only / delegate, recommended model, reasoning effort, minimum capability, route direction, capability gap, and the main decision reasons. Then hand the result to @Visualize and create an interactive routing explanation that visualizes the Lead → Worker choice and candidate differences. Only present results already computed by Agent Router; do not reimplement or modify routing rules in @Visualize.
```

If `@Visualize` is unavailable, Agent Router continues to work normally; use the generated `brief.md`, `data.json`, `data.csv`, and RoutePlan results directly.

## Security and privacy

The Router's accounting and calibration follow these boundaries:

- outcome/usage ledgers do not store prompts, response bodies, source code, or full rollouts;
- Worker self-reported token counts are not treated as trusted accounting evidence;
- missing or unprovable values remain unknown instead of being guessed;
- the Router does not expand Codex tool permissions;
- hooks require user confirmation and client trust;
- complete packages use private Python without modifying system Python/PATH;
- report JSON/CSV exports contain no prompts, response bodies, source code, or raw rollout lines.

## Documentation

User-facing references:

- [v2.6.2 data brief](docs/v2.6.2-report.md)
- [v2.9.3 Keychain hotfix release notes](docs/v2.9.3-release-notes.md)
- [v2.9.3 Stable acceptance boundaries](docs/v2.9.3-stable-acceptance.md)
- [v2.9.2 release notes](docs/v2.9.2-release-notes.md)
- [v2.9.2 Stable acceptance boundaries](docs/v2.9.2-stable-acceptance.md)
- [Decision provider and API Key setup](docs/v2.9.2-decision-onboarding.md)
- [Portable Python and complete packages](skills/codex-luna-subagent-router/references/portable-runtime.md)
- [Routing policy](skills/codex-luna-subagent-router/references/routing-policy.md)
- [Work planning](skills/codex-luna-subagent-router/references/work-planning.md)
- [Token accounting](skills/codex-luna-subagent-router/references/token-accounting.md)
- [Verified outcome collection](skills/codex-luna-subagent-router/references/outcome-collection.md)

For version history and deeper technical changes, see [CHANGELOG.md](CHANGELOG.md) and `docs/`.

## License

[MIT](LICENSE)

## Friendly links

[![认可linux.do](https://ld.xh.do/ld-badge.svg)](https://linux.do)
