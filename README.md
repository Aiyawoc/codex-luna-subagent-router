# Agent Router

**简体中文** | [English](README.en.md)

Agent Router 为 Codex 选择能完成子任务的低成本 Worker。主 Agent 保留决策和验收权，独立任务可以并行处理。

| 选择版本 | 适用场景 | 安装入口 |
|---|---|---|
| **[v2.9.5-rc.4 预发行版](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5-rc.4)** | 需要 GPT-6.3 Astra、按模型控制上下文预算或精简分派统计 | [复制安装提示词](#安装提示词) · [手动安装](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/README.md#手动安装) |
| **[v2.9.3 稳定版](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3)** | 使用 `main` 分支对应的稳定版 | [稳定版安装提示词](#快速开始) · [更新记录](CHANGELOG.md) |

## GPT-6.3 Astra 预发行版

RC.4 将 `astra_high`、`astra_xhigh`、`astra_max` 更新为 `gpt-6.3-astra`。仍有 13 个托管角色，保留主模型、路由模式、并发上限和统计偏好。自适应路由继续使用 Luna、Sol 和 Astra，符合条件的任务也可选 Terra max。通过 ChatGPT 登录 Codex CLI 使用 Astra 6.3 需要 CLI 0.177.1 或更高版本。实际可用档位取决于账号和客户端。

### 安装提示词

将下方整段复制给本地 Codex。已安装旧版本时也用这段提示词。

```text
请为本机安装或升级 Agent Router（$codex-luna-subagent-router）到指定预发行版 v2.9.5-rc.4。
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.5-rc.4

1. 确认系统、原生 CPU 架构和目标范围。下载匹配的 router-2.9.5-rc.4-<平台> 完整包及同名 .sha256，核对文件名和 SHA-256 后解压到独立目录。不要用 latest、Source code 或插件包替代。若当前由插件接管，按本版插件迁移指南处理，避免重复安装。
2. 用新包的 bin/router（Windows 用 bin\router.cmd）先运行 doctor --verify 和 inspect_guided_install --json。项目安装加 --project-root <项目路径> 盘点。校验失败或配置损坏时停止写入并说明原因。
3. 未安装时用 fresh。检测到旧版时，先让我选择 upgrade 或 fresh，已指定则沿用。按范围运行 install --global 或 install --project <项目路径>，显式传 --install-mode 和所选模式。
4. 按包内 references/codex-guided-install.md 完成引导。升级保留已有配置、明确关闭项、自定义角色、hooks 和历史账本，只补问待处理项。全新安装逐项解释并确认委派授权、路由模式、并发上限、验证结果校准、Token 统计与摘要、Default 结构化提问、可选决策服务。保留历史数据。不要自动授信、索取密钥或发起付费请求。
5. 从实际安装路径复查 VERSION、doctor --verify、inspect_guided_install --install-mode upgrade --json 和 route_advisor context。核对 13 个托管角色，确认 astra_high、astra_xhigh、astra_max 均为 gpt-6.3-astra。按已确认的计费方式检查预算，未知用 --billing auto。不要更改主模型或全局上下文窗口。
6. 报告版本、路径、保留的设置、各模型输入预算和未完成项。区分本地配置验证与账号实际可用性，无法确认时明确标注。
```

### RC.4 下载与预算

| 系统 | CPU | 完整包 | 校验文件 |
|---|---|---|---|
| macOS | Apple Silicon | [router-2.9.5-rc.4-macos-arm64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-arm64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-arm64.tar.gz.sha256) |
| macOS | Intel | [router-2.9.5-rc.4-macos-x64.tar.gz](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-x64.tar.gz) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-macos-x64.tar.gz.sha256) |
| Windows | x64 | [router-2.9.5-rc.4-windows-x64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-x64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-x64.zip.sha256) |
| Windows | ARM64 | [router-2.9.5-rc.4-windows-arm64.zip](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-arm64.zip) | [SHA-256](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/router-2.9.5-rc.4-windows-arm64.zip.sha256) |

[校验清单](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/download/v2.9.5-rc.4/SHA256SUMS) · [插件安装与迁移](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/skills/codex-luna-subagent-router/references/plugin-install.md) · [本版完整 README](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/README.md) · [发布说明与预算示例](https://github.com/Aiyawoc/codex-luna-subagent-router/blob/v2.9.5-rc.4/docs/v2.9.5-rc.4-release-notes.md)

以下单位均为 token。默认情况下，Router 用模型默认窗口的 90% 规划。API 标准计价按单次输入判断，超过 272,000 时整次请求进入长上下文计价。API Key 或未知模式额外留出 16,000 的余量，预算上限为 256,000。

| Worker 模型 | Codex 默认窗口 | Codex 最大窗口 | ChatGPT 登录预算 | API Key 或未知预算 |
|---|---:|---:|---:|---:|
| `gpt-6-luna` | 272,000 | 872,000 | 244,800 | 244,800 |
| `gpt-6.1-terra` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.2-sol` | 500,000 | 872,000 | 450,000 | 256,000 |
| `gpt-6.3-astra` | 272,000 | 872,000 | 244,800 | 244,800 |

用 `bin/router route_advisor context` 查看本机预算。确认计费方式后可加 `--billing chatgpt` 或 `--billing api_key`，未知时用 `--billing auto`。规划器先检查单次输入估算，超出预算时拆分批次或列出需缩小范围的任务。预算不改变全局窗口，也无法保证实际账单。ChatGPT 登录的用量仍按套餐和积分规则计算。

## 稳定版 v2.9.3

以下功能、命令和安装步骤适用于稳定版。需要 Astra 6.3 时，请使用上方的 [RC.4 安装提示词](#安装提示词)。

**v2.9.3 Stable 热修复**：修复 macOS Keychain 已有凭据读取及覆盖写入时错误释放指针导致的 SIGSEGV。延续 v2.9.2 的 Decisions API Shadow、第七项安全配置引导和 2.9.1 可靠性修复，不更改实际 Worker 路由。见 [热修复说明](docs/v2.9.3-release-notes.md) 与 [验收边界](docs/v2.9.3-stable-acceptance.md)。

> **普通用户请下载 Release 中与系统和 CPU 匹配的完整包。** GitHub 自动生成的 `Source code.zip/.tar.gz` 不包含私有 Python 运行环境。v2.9.3 完整包内置 CPython 3.13.15，不依赖系统 Python、pip、uv 或 PATH。
>
> v2.9.3 的 Host capability、structured events、PTC 与 benchmark 层保持证据优先：没有当前 Host/version 的真实证据时能力仍为 `unknown`，PTC 回退 native/direct tools；本版不宣称相对 Host default 的质量、Token、延迟或成本优势。

[主要能力](#主要能力) · [快速开始](#快速开始) · [在 Codex 中使用](#在-codex-中使用) · [数据简报](#数据简报) · [配置](#配置) · [常用命令](#常用命令) · [与 @Visualize 配合](#与-visualize-配合) · [安全与隐私](#安全与隐私) · [文档](#文档)

## 原生插件分发（2.9.0）

Release 继续提供原有 `router-*` 完整包，另外提供四个平台的 `router-plugin-*` 完整插件包。插件通过已校验解压目录的本地 marketplace 安装；不会自动启用授权、统计或信任 hooks。完整包与插件共用 Core 和现有历史账本，不应同时成为同一 scope 的生效入口。

请先阅读 [插件安装、迁移与回退](skills/codex-luna-subagent-router/references/plugin-install.md)。`plugin_control inspect` 是只读盘点；`activate` 必须经过明确安装方式、配置、Host 安装与静止状态确认。新插件目录的打包与合成 hooks 已纳入发布验证，但**实际 Desktop marketplace 加载、启用和信任仍需本机验收**，不能仅凭 ZIP/单元测试成功视为已验证。没有迁移需求时继续使用原完整包。

## 主要能力

| 能力 | 作用 |
|---|---|
| **成本优先路由** | 主 Agent 保持用户当前选择；为可下放子任务选择最低足够的 Worker 模型与推理强度。 |
| **整组任务规划** | 一次评估多个可下放子任务；独立任务可并发，有依赖或写入冲突时分波执行。 |
| **三层模型** | `adaptive` 模式可在 Luna → Sol → Astra 中按任务需要升级能力；v2.8 自动 Worker runtime IDs 为 `gpt-6-luna → gpt-6.1-sol → gpt-6-astra`。 |
| **Worker 复用** | 同一工作流、上下文仍有价值且能力足够时，可复用已完成 Worker。 |
| **证据复用** | Lead 把仍有效的已确认事实、证据位置和已完成探索交给 Worker；fresh Worker 也无需重复已经充分的探索。 |
| **验证结果校准** | 可选使用本地已验证结果，对后续路由做保守校准。 |
| **Token 统计** | 可选统计主／子 Agent 的总量、输入、缓存输入、输出与完整度。 |
| **数据简报** | `router report` 以固定面板汇总统计，同时保存 Markdown、JSON 和 CSV。 |
| **统一诊断** | `router diagnostics --json` 只读汇总安装、配置、hooks、账本、插件与 Native Shadow 状态；不会刷新日志或修改 Host trust。 |
| **固定工作负载评估** | `router benchmark_store` 记录 Host default / Luna-only / Adaptive 的成功率、Token、耗时、工具/Worker/重试和可证明成本；只供人工 review，不自动改路由。 |

### 路由策略

| 策略 | 自动 Worker | 适合场景 |
|---|---|---|
| **`luna_only`** | 自动 Worker 只使用 Luna；不适合 Luna 的工作由当前主 Agent 处理。 | 希望自动委派的成本边界最简单。 |
| **`adaptive`** | 在 Luna → Sol → Astra 中选择最低足够的模型与强度。 | 希望兼顾成本、复杂任务可靠性和独立复核。 |

通常：

- **Luna**：清晰、局部、可验证、低失败代价的任务；
- **Sol**：高歧义调试、跨模块因果、竞态和较深推理；
- **Astra**：专家级架构、高失败代价分析和独立复核。

Router 不会替用户切换主 Agent；它只决定是否委派以及 Worker 使用的模型/强度。

### Evidence reuse

委派时，Router 会优先复用 Lead 已经拿到的有效证据，而不是让每个 Worker 从头重复搜索。证据不足、过期、冲突、无法验证来源，或任务明确要求独立复核时，Worker 才重新探索对应部分。

证据复用与 Worker 线程复用无关：即使创建 fresh Worker，也可以把已有证据随 Task Packet 交给它。详细字段与失效条件只在 [Task Packet](skills/codex-luna-subagent-router/references/task-packet.md#evidence-reuse) 定义。

## 快速开始

### 稳定版安装提示词

```text
请安装或升级 Agent Router（$codex-luna-subagent-router）到稳定版 v2.9.3。
https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3

识别系统、原生 CPU 架构和目标范围，下载匹配的 router-2.9.3-<平台> 完整包和同名 .sha256。核对 SHA-256，解压到独立目录。不要使用源码包或覆盖现有插件。
先用新包 bin/router（Windows 用 bin\router.cmd）运行 doctor --verify 和 inspect_guided_install --json。项目级盘点加 --project-root <项目路径>。校验通过、盘点完成后再写入。
未安装时用 fresh。已安装时先让我选择 upgrade 或 fresh，已指定则沿用。使用 install --global 或 install --project <项目路径> 并显式传入 --install-mode。
升级保留已有设置、明确关闭项、历史账本和自定义角色，只补问待处理项。全新安装按包内 references/codex-guided-install.md 依次说明并确认委派授权、路由模式、并发上限、验证结果校准、Token 统计与摘要、Default 结构化提问和可选决策服务。保留历史数据，不自动授信，不索取密钥或发起付费请求。
从实际安装路径核对版本、doctor --verify 和 inspect_guided_install --install-mode upgrade --json，报告路径和未完成项。
```

### 2. 稳定版手动安装

#### 2.1 下载正确的平台包

从 [v2.9.3 Release](https://github.com/Aiyawoc/codex-luna-subagent-router/releases/tag/v2.9.3) 下载：

| 系统 | CPU | 完整包 |
|---|---|---|
| macOS | Apple Silicon / ARM64 | `router-2.9.3-macos-arm64.tar.gz` |
| macOS | Intel / x64 | `router-2.9.3-macos-x64.tar.gz` |
| Windows | x64 | `router-2.9.3-windows-x64.zip` |
| Windows | ARM64 | `router-2.9.3-windows-arm64.zip` |

每个完整包都附带独立 `.sha256`，Release 中同时提供 `SHA256SUMS`。

**当前不提供 Linux 便携包。** Linux 或源码开发可显式使用 Python >= 3.11，见 [便携运行环境说明](skills/codex-luna-subagent-router/references/portable-runtime.md)。

#### 2.2 校验并安装

macOS：

```bash
cd /解压目录/codex-luna-subagent-router
./bin/router doctor --verify
./bin/router inspect_guided_install --json
# 检测到旧安装时先选择：
bash ./install.sh --global --install-mode upgrade
# 或全新重装并重新走完整引导：
# bash ./install.sh --global --install-mode fresh
```

Windows：

```powershell
cd C:\解压目录\codex-luna-subagent-router
.\bin\router.cmd doctor --verify
.\bin\router.cmd inspect_guided_install --json
# 检测到旧安装时先选择 upgrade 或 fresh：
.\bin\router.cmd install --global --install-mode upgrade
```

项目级安装将 `--global` 替换为：

```text
--project <项目路径>
```

安装器会保留已有路由配置、明确的 `off/false`、outcome/usage 账本、非 Router 管理的配置和其他 Agent profiles。需要安装或迁移 hooks 时仍会经过正常的用户确认与信任审查。

#### 2.3 让 Codex 完成安装引导

安装完成后，可以直接在 Codex 中说：

```text
请检查 Agent Router（`$codex-luna-subagent-router`）的安装状态，并按照安装引导完成所有尚未配置的选项。
```

Router 会围绕委派授权、路由策略、并发、校准与 token 统计完成引导；已明确关闭的选项不会被静默重新开启。

#### 2.4 升级注意事项

- 完整包可以用于新安装，也可以升级旧版本；
- 安装器会先校验并在暂存目录准备，失败时回滚；
- 以安装器实际输出的安装路径为准，不要假定固定安装目录；
- 不会修改系统 Python 或 PATH；
- 不会在 hooks 运行时下载 Python 或其它依赖。

## 在 Codex 中使用

Router 的主要价值是让 Codex 在执行任务时自动决定哪些子任务值得委派。安装并授权后，正常下达开发、分析、调试或研究任务即可。

如果希望明确使用本 Skill，可以在 Codex 对话中写：

```text
$codex-luna-subagent-router 按成本优先策略完成这个任务。
```

对于包含多个独立子目标的任务，Router 会先评估整组工作，再决定是否并发创建多个 Worker；不会为了“用满并发”而无意义创建 Agent。

## 数据简报

自 v2.6.2 起提供一键统计简报：

```text
$codex-luna-subagent-router 生成当前项目的数据简报。
```

Codex 会调用 `router report`，并把固定格式面板直接显示在对话中。面板固定包含：

1. **核心指标**
2. **Token 完整度**
3. **已知用量**
4. **模型使用**
5. **验收结果**
6. **需要关注**

同时生成：

- `brief.md`：与聊天面板使用同一模板；
- `data.json`：保留完整嵌套结构和精确 token 整数；
- `data.csv`：UTF-8 BOM 表格，适合 Excel、Numbers、pandas 或其它分析工具。

默认输出目录：

```text
${CODEX_HOME:-$HOME/.codex}/state/codex-luna-subagent-router/reports/
```

`report` **只读取已保存统计，不自动执行 `refresh`**。`partial` / `unavailable` 表示数据未知或不完整，不会被当成 0。

命令行也可以直接使用：

```bash
"$ROUTER" report
"$ROUTER" report --project-root /path/to/project
"$ROUTER" report --all-scopes
"$ROUTER" report --output-dir /path/to/export
```

详细说明见 [v2.6.2 数据简报](docs/v2.6.2-report.md)。

## 配置

首次安装或升级时，Router 可能需要确认以下选项：

| 设置 | 可选项 |
|---|---|
| **Default 模式结构化提问** | 开 / 关，取决于当前 Codex 客户端是否支持。 |
| **长期自动委派授权** | 全局 / 当前项目 / 不安装。 |
| **路由策略** | `luna_only` / `adaptive`。 |
| **最大并发 SubAgent 数** | 保持当前、推荐值或自定义正整数。 |
| **验证结果校准** | `conservative` / `off`。 |
| **主／子 Agent token 统计** | on / off；自动 hooks 或手动采集。 |

项目级设置优先于全局设置。缺失配置会询问；用户已经明确关闭的配置不会被当成“缺失”。

## 常用命令

先使用安装器实际输出的 Skill 路径：

```bash
ROUTER="/实际安装路径/codex-luna-subagent-router/bin/router"
```

常用命令：

```bash
"$ROUTER" doctor --verify
"$ROUTER" inspect_guided_install --json
"$ROUTER" route_advisor stats
"$ROUTER" token_usage stats
"$ROUTER" turn_usage stats
"$ROUTER" report
```

Windows 将启动器替换为实际安装路径下的 `bin\router.cmd`。

需要查看或恢复历史统计时，可使用现有 `stats` / `preview` / `refresh` 命令。`refresh` 是显式操作；普通 `stats` 和 `report` 不会偷偷扫描日志。

## 与 @Visualize 配合

如果当前 ChatGPT 客户端提供 `@Visualize`，可以让 Agent Router 先生成结构化结果，再交给 `@Visualize` 做交互式展示。**Agent Router 仍是路由与统计事实来源，@Visualize 只负责可视化，不重新计算路由，也不把缺失数据补成 0。**

下面这些提示词可以直接复制使用。

### 1. 数据简报交互面板

```text
$codex-luna-subagent-router 生成当前项目的数据简报。然后交由 @Visualize 使用本次生成的 data.json 制作一个交互式数据面板：展示主 / 子 Agent Token 占比、模型与 reasoning effort、输入 / 缓存输入 / 输出、缓存命中率、完整度和需要关注项；支持按模型、Agent 类型和状态筛选。partial / unavailable 保持未知，不按 0 处理。
```

### 2. Token 与缓存趋势

```text
$codex-luna-subagent-router 生成当前项目的数据简报。然后交由 @Visualize 使用本次生成的 data.json 制作 Token 与缓存趋势视图：按 turn 展示输入、缓存输入、输出和缓存命中率，区分主 Agent / SubAgent 以及 model / reasoning effort，并突出高输入低缓存命中、异常增长和 incomplete turn。缺失或不可用的数据保持未知，不自行推断。
```

### 3. RoutePlan / Worker DAG

```text
$codex-luna-subagent-router 为当前任务生成结构化 RoutePlan / 工作计划，只规划，不执行 Worker。然后交由 @Visualize 将本次计划制作成 Worker DAG：展示 Lead、wave、task_id、依赖关系、Worker model / reasoning effort、minimum capability、capability gap reason、fresh / reuse、读写所有权和 Evidence reuse。以 Agent Router 生成的 RoutePlan 为唯一事实来源，不由 @Visualize 重新计算路由。
```

### 4. 路由决策解释

```text
$codex-luna-subagent-router 根据当前任务生成路由决策与候选对比，包含 lead_only / delegate、推荐 model、reasoning effort、minimum capability、route direction、capability gap 和主要决策理由。然后交由 @Visualize 制作交互式路由解释视图，用图形展示 Lead → Worker 的选择过程和候选差异。只展示 Agent Router 已计算的结果，不在 @Visualize 中重新实现或修改路由规则。
```

`@Visualize` 不可用时，不影响 Agent Router 的正常工作；仍可直接使用 `brief.md`、`data.json`、`data.csv` 和 RoutePlan 结果。

## 安全与隐私

Router 的统计与校准设计遵循以下边界：

- 不把 prompt、回复正文、源码或完整 rollout 写入 outcome/usage 账本；
- 不让 Worker 自报 token 作为可信统计来源；
- 缺失或无法证明的数据保持未知，不猜测补齐；
- 不扩大 Codex 本身的工具权限；
- hooks 需要用户确认和客户端信任；
- 完整包使用私有 Python，不修改系统 Python/PATH；
- `report` 导出的 JSON/CSV 不包含 prompt、回复正文、源码或原始 rollout 行。

## 文档

面向使用者：

- [v2.8.3 稳定版验收](docs/v2.8.3-stable-acceptance.md)
- [v2.9.0 稳定版验收](docs/v2.9.0-stable-acceptance.md)
- [v2.8.0 稳定版验收](docs/v2.8.0-stable-acceptance.md)
- [v2.7.0 稳定版验收](docs/v2.7.0-stable-acceptance.md)
- [v2.7 专项说明](docs/README-v2.7.md)

- [v2.6.2 数据简报](docs/v2.6.2-report.md)
- [v2.9.3 Keychain 热修复说明](docs/v2.9.3-release-notes.md)
- [v2.9.3 Stable 验收边界](docs/v2.9.3-stable-acceptance.md)
- [v2.9.2 发布说明](docs/v2.9.2-release-notes.md)
- [v2.9.2 Stable 验收边界](docs/v2.9.2-stable-acceptance.md)
- [决策供应商与 API Key 配置](docs/v2.9.2-decision-onboarding.md)
- [便携 Python 与完整包](skills/codex-luna-subagent-router/references/portable-runtime.md)
- [路由策略](skills/codex-luna-subagent-router/references/routing-policy.md)
- [工作规划](skills/codex-luna-subagent-router/references/work-planning.md)
- [Token 统计](skills/codex-luna-subagent-router/references/token-accounting.md)
- [验证结果收集](skills/codex-luna-subagent-router/references/outcome-collection.md)

版本历史和更详细的技术变更见 [CHANGELOG.md](CHANGELOG.md) 与 `docs/`。

## License

[MIT](LICENSE)

## 友情链接

[![认可linux.do](https://ld.xh.do/ld-badge.svg)](https://linux.do)
