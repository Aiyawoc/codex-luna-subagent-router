# Agent Router

**v2.9.5-rc.4** moves Astra Workers to GPT-6.3 and sizes work packets by model and billing source. See the [migration notes and budget matrix](docs/v2.9.5-rc.4-release-notes.md).

[简体中文](README.md) | **English**

**Keep the Lead model selected by the user, and delegate suitable subtasks to lower-cost Workers that are still sufficient for the job.**

**Agent Router** is a cost-first SubAgent routing Skill for Codex. It can choose **Luna / Terra / Sol / Astra + reasoning effort** per task, plan a whole workload, run independent Workers concurrently, calibrate routing from verified outcomes, and optionally track main/child token usage. Terra currently offers only a restricted max economy option.

Current stable release: [**v2.9.3**](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)

This RC retains enhanced `adaptive` ownership (observational ~30% goal), `adaptive_aggressive` (observational ~50% goal), and the opt-in v2.9.4 Decision Shadow integration. The percentages are evaluation goals, not worker quotas or measured achievements. See the [ownership policy](docs/v2.9.5-adaptive-ownership.md) and [current migration notes](docs/v2.9.5-rc.2-release-notes.md).

The v2.9.4-rc.2 offline configuration/context checks, visible credential setup, safe provider phase diagnostics and up-to-30-second budgets remain available. Configuration, credential readability and API success are separate gates. See [diagnostics and setup](docs/v2.9.4-rc.2-diagnostics.md).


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
| **Models and economy option** | The static baseline is `gpt-6-luna → gpt-6.2-sol → gpt-6.3-astra`; `gpt-6.1-terra/max` is an economy option only for eligible tasks with the required evidence. |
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
| **`adaptive`** | Keep the Luna → Sol → Astra static baseline; verified-failure escalation or enabled radar selection can choose Terra max for eligible work. | Balance cost, difficult-task reliability, and independent review. |
| **`adaptive_aggressive`** | The same model and authority boundaries, with earlier transfer of independent work packages. | Delegate more work when the expected net benefit is positive. |

Typical routing intent:

- **Luna:** clear, local, verifiable work with low failure cost;
- **Sol:** ambiguous debugging, cross-module causality, races, and deeper reasoning;
- **Astra:** expert architecture, high-consequence analysis, and independent review.

The Router does not switch the user's Lead model. It decides whether to delegate and which Worker model/effort to use.

### Model migration and website scores

All 13 role names and existing routing choices stay in place. The Astra high, xhigh and max profiles now bind to `gpt-6.3-astra`. Sol stays on `gpt-6.2-sol`. Verify exact model and effort support before dispatch. Historical Lead identities, outcomes and rates remain separate.

Run `bin/router route_advisor context` to inspect budgets. Use `--billing chatgpt` for a confirmed ChatGPT sign-in or `--billing api_key` for Codex with an API key. Unknown billing keeps the API guard. The planner checks `estimated_input_tokens` before combining or dispatching tasks. Codex global settings are left intact.

Terra max is limited to non-micro, bounded, fully verifiable scan, research, review, verification or other tasks with shallow/medium reasoning and low/medium failure cost. It may participate in bounded escalation based on locally verified failures under conservative calibration, or in enabled radar selection. It cannot lower a Sol/Astra capability floor or replace implementation, deep-debugging or architecture routes. The static defaults and `luna_only` boundary remain unchanged.

Website score retrieval is already connected to `route_advisor plan`: a ready Worker wave may fetch or reuse the fixed CodexRadar total-score feed. It is disabled by default. `observe` records alternatives; `select` may apply an eligible improvement within capability, Host-evidence and configured cost/effort limits. This is a dated benchmark batch, not live intelligence measurement or a general multi-source crawler. Unavailable data or no eligible improvement preserves the baseline. See [radar configuration and data-use requirements](skills/codex-luna-subagent-router/references/radar-selection.md).

## Quick start

### 1. Recommended: let Codex / an Agent perform the install / upgrade

You can paste this into Codex:

```text
Install or upgrade Agent Router (Skill ID: `$codex-luna-subagent-router`) to stable v2.9.3:
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3

Detect the operating system and CPU architecture first, then download the matching
router-2.9.3-<platform> complete package and checksum files.
Do not substitute GitHub's automatic Source code.zip/.tar.gz archive.

Verify SHA256, run the bundled doctor --verify, then check whether Agent Router is
already installed at the target:
- If not installed, continue as a fresh install.
- If installed, ask me to choose upgrade or fresh before replacing anything; do not choose for me.
  - Upgrade preserves/migrates explicit configuration and historical ledgers, asking only for missing/stale choices.
  - Fresh re-runs the complete seven-choice guide but does not silently delete historical ledgers, backups, or unrelated user files.

Ask the seven core choices in this order and explain what each controls before asking:
1. Standing automatic-delegation authorization
2. Automatic routing mode
3. Maximum concurrent SubAgents
4. Verified Outcome Calibration
5. Token accounting and completion summaries
6. Default-mode structured questions
7. Optional decision model: enable/disable, provider selection and secure API key setup (Shadow only, disabled by default)

If hooks must be installed or migrated, ask normally and use the client's trust review;
do not grant trust automatically.
```

### 2. Manual installation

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
