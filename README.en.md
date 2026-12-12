# Agent Router

[简体中文](README.md) | **English**

Agent Router chooses a cost-effective Worker for each Codex subtask. Your current Lead retains final decisions and verification. You can route by difficulty, cap concurrency and reuse verified evidence.

**Stable [v2.9.5](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5)** · [Copy the installation prompt](#installation-prompt) · [Manual installation](#manual-installation) · [Model budgets](#models-and-context-budgets) · [Release notes](docs/v2.9.5-release-notes.md)

[Upgrade and acceptance checks](docs/v2.9.5-stable-acceptance.md) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)

## What changed

- **GPT-6.3 Astra** powers the high, xhigh and max profiles. Upgrades from v2.9.3 keep all 12 existing role names, add Terra max and move Sol to GPT-6.2. Upgrades from RC.4 retain all 13 bindings. ChatGPT sign-in with Astra 6.3 in Codex CLI requires CLI 0.177.1 or later. Verify support for the exact model and effort on the current account and client before dispatch.
- **Model and billing settings determine the input budget**. The planner checks estimated input before batching and dispatch. It splits batches or flags tasks that need a narrower scope. It leaves the Lead and global Codex window unchanged.
- **Adaptive routing** can hand off bounded, verifiable work packages. The more proactive `adaptive_aggressive` mode is optional. Upgrades preserve your routing choice. Web scoring and the decision provider default to off.
- **Delegation statistics work independently**. Use `delegation_stats --json` without collecting token logs. Full token accounting starts off for new installs. Upgrades preserve your choice.

## Quick start

### Installation prompt

Copy the entire block into your local Codex session for a new installation or upgrade pinned to **v2.9.5**.

```text
Install or upgrade Agent Router ($codex-luna-subagent-router) to stable v2.9.5.
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5

1. Identify the OS, native CPU architecture and target scope. Download the matching router-2.9.5-<platform> complete archive and its .sha256 file. Verify the filename and SHA-256 before extracting to a separate directory. Avoid latest, source archives and plugin bundles. If a plugin owns the scope, follow this release's plugin migration guide and avoid a second installation.
2. Run doctor --verify and inspect_guided_install --json with the new package's bin/router (bin\router.cmd on Windows). Add --project-root <path> to the inventory for a project install. Stop before writing if verification fails or configuration is corrupt.
3. For a new installation use fresh. If already installed, ask me to choose upgrade or fresh before replacement unless I already specified it. Use install --global or install --project <path> with the selected --install-mode.
4. Follow references/codex-guided-install.md in the bundle. On upgrade preserve explicit settings including disabled options, custom profiles, hooks and ledgers. Ask only about pending choices. For fresh setup explain and confirm delegation permission, routing mode, concurrency, outcome calibration, token accounting and summaries, Default structured questions and the optional decision provider, in that order. Keep historical data. Do not grant trust, request secrets or make paid calls.
5. From the installed path verify VERSION, doctor --verify, inspect_guided_install --install-mode upgrade --json and route_advisor context. Check all 13 managed profiles, including astra_high, astra_xhigh and astra_max on gpt-6.3-astra. Use --billing chatgpt for confirmed ChatGPT sign-in, --billing api_key for an API key, or --billing auto if unknown. Leave the Lead and global context window unchanged.
6. Report the version, path, preserved settings, per-model input budgets and pending steps. Report local checks and actual account availability separately. Flag anything unverified.
```

### Manual installation

Download one complete package and its checksum. Complete packages include CPython 3.13.15. GitHub source archives omit the runtime. See [SHA256SUMS](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/SHA256SUMS) and the [native plugin guide](skills/codex-luna-subagent-router/references/plugin-install.md). Linux users can follow the [source runtime guide](skills/codex-luna-subagent-router/references/portable-runtime.md) as there is no Linux portable package.

| OS | CPU | Complete package | Checksum |
|---|---|---|---|
| macOS | Apple Silicon | [router-2.9.5-macos-arm64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-macos-arm64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-macos-arm64.tar.gz.sha256) |
| macOS | Intel | [router-2.9.5-macos-x64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-macos-x64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-macos-x64.tar.gz.sha256) |
| Windows | x64 | [router-2.9.5-windows-x64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-windows-x64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-windows-x64.zip.sha256) |
| Windows | ARM64 | [router-2.9.5-windows-arm64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-windows-arm64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5/router-2.9.5-windows-arm64.zip.sha256) |

**Verify before extracting**. Run the matching example in the download directory, substituting the filename for your CPU. Stop on a failed check.

macOS Apple Silicon

```bash
shasum -a 256 -c router-2.9.5-macos-arm64.tar.gz.sha256
```

Windows x64 PowerShell

```powershell
$archive = 'router-2.9.5-windows-x64.zip'
$expected = (Get-Content -Raw "$archive.sha256").Trim()
if ("$((Get-FileHash -Algorithm SHA256 $archive).Hash)  $archive" -ne $expected) {
    throw 'SHA-256 mismatch'
}
```

Extract to a separate directory. From the extracted `codex-luna-subagent-router` directory run these read-only checks first. On Windows use `.\bin\router.cmd` in place of `./bin/router`. For a project installation pass `--project-root <path>` to the inventory command.

```bash
./bin/router doctor --verify
./bin/router inspect_guided_install --json
```

**Run one command** based on the inventory. If already installed, choose whether to retain settings or repeat all seven guided choices. For a project install replace `--global` with `--project <path>`.

| Mode | Command |
|---|---|
| Upgrade an existing installation | `./bin/router install --global --install-mode upgrade` |
| First install or full setup | `./bin/router install --global --install-mode fresh` |

Complete pending choices using the [setup guide](skills/codex-luna-subagent-router/references/codex-guided-install.md). Return to your project and use the installed path printed by the installer to run `doctor --verify`, `inspect_guided_install --install-mode upgrade --json` and `route_advisor context`. Use the same `--project-root` for project inventory. Review any client trust prompts separately.

## Models and context budgets

Values are in tokens before any local overrides. Codex maximum is the capacity limit. Router starts with 90% of the default window. API Standard pricing switches the entire request to long-context rates above 272,000 input tokens. For API keys and unknown billing, Router also reserves 16,000 tokens below that threshold and caps the budget at 256,000.

| Worker model | Codex default | Codex maximum | ChatGPT sign-in budget | API key or unknown budget |
|---|---:|---:|---:|---:|
| `gpt-6-luna` | 272,000 | 872,000 | 244,800 | 244,800 |
| `gpt-6.1-terra` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.2-sol` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.3-astra` | 272,000 | 872,000 | 244,800 | 244,800 |

Run `bin/router route_advisor context` to inspect effective budgets. Pass `--billing chatgpt` or `--billing api_key` when confirmed. The flag takes precedence over `context_billing` in `routing.json`, which defaults to `auto`. ChatGPT usage follows plan and credit rules. Budgets are estimates and new tool results can still cross a pricing threshold. Supply `estimated_input_tokens` per task and split tasks listed in `context_blocked_task_ids` before replanning. See [examples, long-context options and sources](docs/v2.9.5-release-notes.md).

[Capabilities](#capabilities) · [Quick start](#quick-start) · [Using it in Codex](#using-it-in-codex) · [Data brief](#data-brief) · [Configuration](#configuration) · [Common commands](#common-commands) · [Using with @Visualize](#using-with-visualize) · [Security and privacy](#security-and-privacy) · [Documentation](#documentation)

## Native plugin distribution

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
| **Delegation statistics** | `router delegation_stats --json` counts candidates, ready plans, linked launches and independent acceptances without reading token logs. |
| **Optional token accounting** | New installations default to off. Upgrades retain the selected mode and usage history. |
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

### Economy option and website scores

Terra max is limited to non-micro, bounded, fully verifiable scan, research, review, verification or other tasks with shallow/medium reasoning and low/medium failure cost. It may participate in bounded escalation based on locally verified failures under conservative calibration, or in enabled radar selection. It cannot lower a Sol/Astra capability floor or replace implementation, deep-debugging or architecture routes. The static defaults and `luna_only` boundary remain unchanged.

Website score retrieval is already connected to `route_advisor plan`: a ready Worker wave may fetch or reuse the fixed CodexRadar total-score feed. It is disabled by default. `observe` records alternatives; `select` may apply an eligible improvement within capability, Host-evidence and configured cost/effort limits. This is a dated benchmark batch, not live intelligence measurement or a general multi-source crawler. Unavailable data or no eligible improvement preserves the baseline. See [radar configuration and data-use requirements](skills/codex-luna-subagent-router/references/radar-selection.md).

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

Fresh setup explains and confirms seven choices in order. Upgrades ask about pending choices and retain explicit `off` and `false` values. Project settings override global settings.

| Order | Setting | Choices |
|---|---|---|
| 1 | Standing delegation permission | Global, current project or skip standing permission |
| 2 | Routing mode | `luna_only`, `adaptive`, `adaptive_aggressive` |
| 3 | Concurrent Workers | Keep current, use the recommended 3 or choose a positive integer within client limits |
| 4 | Verified-outcome calibration | `conservative` or `off` |
| 5 | Token accounting and completion summary | Off for new installs, optional hooks or manual collection |
| 6 | Structured questions in Default mode | On or off when supported by the client |
| 7 | Decision provider | Off by default, optional observe-only Shadow mode with credentials configured locally |

## Common commands

Use the actual Skill path printed by the installer:

```bash
ROUTER="/actual/install/path/codex-luna-subagent-router/bin/router"
```

Common commands:

```bash
"$ROUTER" doctor --verify
"$ROUTER" inspect_guided_install --json
"$ROUTER" route_advisor context
"$ROUTER" delegation_stats --json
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

- [v2.9.5 migration and budget examples](docs/v2.9.5-release-notes.md)
- [Installation and upgrades](skills/codex-luna-subagent-router/references/codex-guided-install.md)
- [Decision Shadow checkpoints](docs/v2.9.4-shadow-checkpoints.md)
- [Offline checks and diagnostics](docs/v2.9.4-rc.2-diagnostics.md)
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
