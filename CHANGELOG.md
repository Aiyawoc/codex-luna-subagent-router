# Changelog

## 2.9.5 · Stable (2026-12-12)

- 正式发布 GPT-6.3 Astra、GPT-6.2 Sol、Terra max 经济备选与 Luna 的 13 个托管角色。保留旧 Lead、历史回执、用户设置及自定义角色。与 RC.4 的路由实现和绑定一致。
- `route_advisor context` 分列 Codex 窗口和计费保护。合批、依赖和派遣预检使用各模型的预计输入预算，保留全局窗口设置。
- 增强 `adaptive` 的完整工作包分派，增加可选的 `adaptive_aggressive` 和 `delegation_stats`。新装默认关闭完整 Token 统计，升级保留原选择和账本。可选网页评分与 Decision Shadow 默认关闭。
- [发布说明](docs/v2.9.5-release-notes.md) · [升级与验收](docs/v2.9.5-stable-acceptance.md) · [安装提示词](README.md#安装提示词)

## 2.9.5-rc.4 · GPT-6.3 Astra and context budgets (2026-12-12)

- Astra 自动档位迁移到 `gpt-6.3-astra`。继续识别旧 Lead、回执、历史规划和费用，旧样本不会用于新一代校准。
- 分开记录 Codex 默认窗口、最大窗口、API 总窗口和标准输入计费上限。新增 `route_advisor context`。计费来源未知时按 API 保守规划。
- 按任务估算控制合批、依赖放行、雷达选型与派遣前复核。保留用户全局配置和原有路由策略。详见[升级说明](docs/v2.9.5-rc.4-release-notes.md)。

## 2.9.5-rc.3 · Lean Delegation candidate (2026-11-18)

- 新安装默认关闭 Router Token Accounting，交给Codex原生用量视图；升级保留用户已有on/off、hooks和历史Token账本。完整Token读取、导出与手动统计均保留为明确启用的兼容功能，不自动删除数据或信任。
- 新增不访问Token账本/转录的 `bin/router delegation_stats --json`：按规划识别可移交工作包和ready Worker；通过Materialized后执行的带 `--plan-id` / `--worker-id` 的Outcome begin建立脱敏关联；区分计划、报告的实际创建、完成、可信验收，不根据规划伪造spawn。
- `adaptive`支持显式 `handoff_ready=true` 且声明implement/test/repair闭环的低风险、可验证有界交付，即使纯推理强度为shallow；机械查询、micro、高风险仅按原能力和收益规则，不为比例达标强制创建Worker。`adaptive_aggressive`保持更积极工作包移交。
- 新规划日志仅增加哈希Worker键、脱敏model/effort与候选计数；新增独立`delegation-links.jsonl`，不修改旧outcomes/receipts格式。未知模型身份不能变成verified pass。保留原3 Worker单波、权限、依赖冲突、Materialization Gate、Decision Shadow和Radar边界。
- 本候选需要独立CI、发行包和真实Desktop安装/派遣验收；离线测试不证明Host真实选型或成本节省。详细操作见 `docs/v2.9.5-rc.3-lean-delegation.md`。

## 2.9.5-rc.2: GPT-6.2 models and Terra max economy option (2026-11-18)

- 新自动Sol/Astra Worker更新为`gpt-6.2-sol` / `gpt-6.2-astra`，保留同名托管profile与既有effort边界；原`routing.json`、Decision Shadow和用户选择保持有效。
- 旧Sol/Astra退出新自动候选，保留旧Lead、请求/观察身份、历史outcome/usage与价格；不把旧模型样本改名为新模型证据。用户明确override继续受原Host与权限边界约束。
- 新增`gpt-6.1-terra/max`受限经济备选，仅用于有界、可验证、低/中失败代价的浅/中等只读/复核类任务。静态基准不变；conservative下有本地失败证据的有界升级可选Terra，雷达select另受Host证据及用户tier/effort/成本上限约束，均不能降低Sol/Astra最低能力。
- 继续沿用可选CodexRadar固定总分抓取、observe/select及失败回退；本轮真实网页读取和协议解析通过，不代表生产已启用或模型质量/节约收益验证。
- 补充GPT-6.2前缀与fresh retry规则，不新增Responses会话管理，不改变每任务最多2次attempt、Luna-only或并发隔离。详细迁移、来源与验收边界见`docs/v2.9.5-rc.2-release-notes.md`。

## 2.9.5-rc.1: Ownership-aware Adaptive + Radar candidate (2026-11-03)

- 晋升本机开发提交 `ddad15a`：已有 `adaptive` 增强完整工作包委派，观察目标约30%；新增 `adaptive_aggressive` 进一步委派浅层但可完整交付的工作包，观察目标约50%。百分比不进入生产配额控制，也不代表实测达标。
- 保留 `luna_only`，且两种 adaptive 均支持原本的最低能力、Host精确身份、并发与读写隔离、Conservative校准和Outcome回执。机械查询、micro与显式Lead保留职责不为提高份额而委派。
- 在已确定 `ready_worker_ids` 后加入可选的 IQ 批次读取/择模；默认关闭，必须取得站方相应集成许可后才能启用，`observe`与`select`均有严格能力、档位、成本和历史失败边界，失败回退原计划。
- 当前RC不替换用户主Agent、不自动重录Keychain、不开启新的付费 API、也不改变 Decision Shadow 执行权限；完整行为和回退见 `docs/v2.9.5-rc.1-test-guide.md`。
- 开发阶段通过866项源码测试与macOS ARM64完整包冒烟；四平台RC发行包必须在精确Tag上重新通过发布门禁。自然工作流的30%/50%净用量与质量收益需另外实测。

## 2.9.5-dev.2: Adaptive ownership goals（2026-11-02）

- 主动移交独立分析/实现直接进入adaptive；新增adaptive_aggressive，进一步移交简单但完整的工作包。30%/50%为观察目标，不是用量达标声明或运行时配额。
- 只读工作区分机械工具与独立分析；同层同档不再单独否决bounded推理所有权。retain、micro、Host、权限、冲突、并发、模型与成本边界不放宽。
- 配置及所有读取/验证路径共同支持三种模式；切换不重录Key、不动Decision/Radar授权。规划记录策略版本/所有权转换数，不伪造实际用量占比。
- 继承dev.1雷达代码；本机源码候选，不覆盖生产RC.2或自动开启激进档。

## 2.9.5-dev.1: Delegation-time IQ comparison (unreleased)

- Add optional CodexRadar total-score comparison only after the existing planner confirms ready SubAgents. A ready wave shares one bounded public snapshot; no local-only or already-running task triggers retrieval.
- Preserve explicit model/effort and capability boundaries, Luna-only, Host checks and verified local failure evidence. Composite score/estimated cost/time can rank authorized candidates; lower effort requires distinct verified local evidence. `observe` preserves routes; `select` changes only authorized route fields.
- Explicit data-use attestation/configuration, fixed endpoint and schema, no secrets or task data uploaded, bounded cache/refresh and fail-closed deterministic fallback. Separate plan-correlated receipts and read-only report counters.
- Development candidate only: no production install/config changes, paid API requests, new Worker families, or Stable/Release promotion.

## 2.9.4-rc.2: 分阶段诊断、离线预检与30秒上限（2026-11-02）

- 新增 `decision_check [request.json]`：不调用 API、不写账本，独立核对生效配置和上下文字段，明确报告 `state.task_scope` 层级错误和六轴枚举错误。配置有效不等于凭据可用；显式 `--check-credential` 才在受控子进程中读取当前凭据，不发送 HTTP 请求。
- Provider 子进程增加白名单阶段和耗时，父进程在超时/崩溃后保留最后阶段；仅保存阶段枚举、时长和 HTTP 状态码，不保留 stderr 原文、密钥或请求正文。
- 分开 `timeout_ms`（传输）、`credential_timeout_ms`（凭据）和 `total_timeout_ms`（整体等待）；支持显式设置30,000ms。30秒整体上限不再自动变成31秒；旧配置不自动提高等待/消费上限。启动、轮询和清理仍可能产生少量观测耗时偏差。
- 自动调用及凭据检查禁用子进程内的 macOS Keychain 交互，需授权时明确返回 `credential_interaction_required`，不等待隐藏提示，不修改 ACL；凭据读取另有有界时限。
- 向导可保留已有同供应商凭据；新增 `--open-terminal` 打开可见 macOS Terminal 并返回待操作回执。保存配置/密钥不冒充 API 验证成功；禁止 getpass 回退为明文输入。
- DNS、TLS、传输超时、HTTP拒绝、响应无效与本地整体截止分别报告。无重试、预算/去重、Shadow无执行权限和原规划隔离保持不变。见 `docs/v2.9.4-rc.2-diagnostics.md`。

## 2.9.4-rc.1: Planner-integrated Decision Shadow（2026-11-02）

- 在正常 `route_advisor plan` CLI 入口自动衔接可选 Shadow checkpoint，不再要求 Lead 另执行 `decision_shadow`。确定性计划先完成，观察结果不参与实际模型、权限、Worker 数或执行形状选择；纯 `plan_work()` 仍无网络。
- 每份计划输出与 `planning.jsonl` 使用同一 `plan_id`；新 `decision-events.jsonl` 记录 considered / skipped / attempted / available / unavailable，结果账本通过 plan_id、checkpoint_id 和任务 hash 精确关联，保留基线六轴用于只读差异分析。
- 新增明确的 `automatic_checkpoints` 选择，旧 `enabled=true` 不会静默启用额外自动 API 调用。引导第七项补问该选择；单独开启时保留现有供应商的 Keychain/env 来源与超时，不重新读取或保存密钥。
- 正常计划可附 `decision_context`（一个活动 task_id 对应的 state 和可选 checkpoint）；无事实、微任务、已完成工作、不必要 checkpoint 或旧调用缺少 context 均记录跳过原因，不凭已有分类伪造证据。
- 默认跨同一 CODEX_HOME 的自动调度尝试预算为每24小时20次、冷却30秒、同任务同证据10分钟去重、请求体16KiB。原子预留在网络前完成；网络期间不持账本锁，不自动重试，失败仍占用尝试次数。预算是请求次数/体积约束，不是美元计费硬上限。
- 自动 Provider 在有总时限的本地 OS 子进程运行（非 Codex SubAgent）；Keychain 原生崩溃或阻塞不会使原规划进程退出，超时终止也不自动重试。仅传递白名单配置，密钥不进入参数或 IPC。
- `report` 增加调用来源、触发/跳过原因、无终态尝试、精确关联结果与六轴差异；保留旧账本为 legacy_unknown。Planner 关联不冒充 Desktop 自然触发证据，差异率不冒充准确率。
- 增加纯离线与本地 loopback CLI 集成测试；不访问用户 Keychain、OpenAI API 或生产账本。真实 Host 接入仍须安装候选、明确开启并加载新 Skill 后验收。详见 `docs/v2.9.4-shadow-checkpoints.md`。

## 2.9.3: macOS Keychain cleanup hotfix（2026-10-29）

- 修复 v2.9.2 首次真实 Decisions Shadow CLI 验收发现的 macOS Keychain `SIGSEGV`：`SecKeychainItemFreeContent` 的 C 参数应为 `(attrList, data)`，旧版错误地传入 `(data, NULL)`，在成功取回条目后的释放路径发生原生崩溃。
- 读取 `_mac_load` 与已有条目覆盖写入 `_mac_save` 共用 ABI 正确的清理函数。仅当系统实际返回非空数据缓冲区才释放；返回的 `SecKeychainItemRef` 独立通过 `CFRelease` 释放。设置显式 ctypes 参数／返回类型；失败时仍尝试释放 item，补充空指针保护。
- 新增 7 项隔离回归，覆盖读取、覆盖写入、创建新条目、缺失条目、空数据、解码异常和清理异常；测试使用内存假凭据，不触碰真实 Keychain。
- 不改变 `routing.json`、API Key 内容、用户默认选项、已有账本、自动 Worker 模型或 Decision Shadow 权限。OpenAI API 原生联网、真实 macOS Keychain 的下一轮用户验收仍不得以 Mock 测试冒充 PASS。
- 通过 `v2.9.3` 全新不可变 tag/Release 交付，不覆盖 `v2.9.2` 文件。详见 `docs/v2.9.3-release-notes.md` 与 `docs/v2.9.3-stable-acceptance.md`。

## 2.9.2: Stable（2026-10-29）

- 从已通过四平台 Source CI 与 Portable Runtime 的 `v2.9.2-rc.1` 晋升；安装引导新增显式 **Q7 决策供应商选择**，默认关闭，可在安装后重复运行配置引导。现有六项的次序与已明确选择保持不变。
- 正式接入官方 `gpt-6-luna` Decisions API 的 **Shadow-only provider**，严格校验官方 `choice/predicate/score` 请求／返回、身份、拒绝与错误。绝不让 Shadow 输出直接提升 Worker 模型、执行权限、并发或主线程预算。
- API Key 支持交互式本机 Keychain / Windows Credential Manager，或安全注入运行进程的环境变量。配置、日志、命令参数和历史账本不保存密钥；旧的 `openai_decisions` 占位状态需新一轮明确确认，避免升级时突然发起付费请求。
- 一并纳入 2.9.1 RC.1–RC.4 的 hook／账本时序、Windows 文件句柄、当前模型白名单一致性、项目 AGENTS 来源审计修复。历史型号仍保留只读兼容，不把旧 Luna/Terra 作为新自动候选。
- 四平台完整包与默认四事件插件均由 Stable workflow 在精确 main 提交上重新构建，验收后生成独立校验与 `SHA256SUMS`。可选六事件插件仍为受控验收变体，不自动开启。
- **声明边界**：平台打包、安装、回退和 Mock GA 契约经自动化验收；真实 Desktop 的 Keychain 授权、实际 API Shadow 端到端触发、Host trust、用量归属及路由成本收益不在自动化 PASS 范围内。Stable 发布不附带任何相对 Host default 的节约或质量提升承诺。详见 `docs/v2.9.2-stable-acceptance.md`。

## 2.9.2-rc.1: Decisions API + guided provider onboarding（2026-10-29）

- 从 v2.9.1-rc.4 的三层 GPT-6 自动路由与严格模型来源审计继续；**不调整 Luna/Sol/Astra 自动路由表**。
- 将安装/升级由六项扩展为七项：第七项明确询问是否启用可选决策模型，允许选择 OpenAI Decisions、TypeSafe System One、JEV 本地 /ask 或自定义兼容 HTTP。缺少明确用户选择的升级继续询问；已明确关闭或存在既有有效开启配置时不重复提问。默认关闭。
- 新增可随时重新运行的 `configure_decision_engine --scope user --guided`，支持项目级作用域、关闭、重配置及无 TTY 的只配置环境变量模式；密钥隐藏输入，只写入 macOS Keychain／Windows Credential Manager，或由真实运行时提供环境变量，永不存入 routing.json、CLI 参数或历史账本。
- `openai_decisions` 不再是无网络占位符：依据 2026-10 的 GA 契约调用固定 `POST https://api.openai.com/v1/decisions`，仅 `gpt-6-luna`。将既有 `choice/noul/score` 映射为官方 `choice/predicate/score`，严格校验身份、概率、拒绝、模型、用量和错误；不接受重定向，不把凭据发送到自定义地址。
- 决策仍是可选、Checkpoint 触发的 **Shadow 观察**：未启用／密钥不足／401、429、超时、schema 错误等均失败保守处理；不授权更昂贵 Worker、不改变执行权限、任务计划或并发。保留原 JEV/HTTP 兼容。
- 本版本为独立 RC 候选，实际 API 连接由用户先前独立验证过，不把本项目 Mock 测试冒充新版本的真实 Host 端到端验收；保留所有现有账本、旧模型兼容记录与受限凭据边界。

## 2.9.1-rc.3: Transcript descriptor ownership（2026-10-23）

- 修复四平台 CI 暴露的真实文件描述符泄漏：精确终止查询缺少 turn_id 或使用非 rollout 来源时，在打开日志之前拒绝，继续返回 exact_terminal_identity_required，不放宽身份要求。
- 查询和缓存准备移至打开文件之前；fdopen 成功后明确转交描述符所有权，包装失败时释放原始描述符，正常返回、保守拒绝及异常路径均受资源释放保护。
- 新增 11 项跨平台资源生命周期回归。未修改原失败断言、忽略 Windows 清理错误或跳过失败测试；不改路由、信任、账本 schema、用量计算或生产安装。
- 产品候选版本为 RC.3，避免覆盖既有 RC.2 包。reader/cache 协议仍为 2.9.1-rc.2，因为解析和缓存结构未改变；hook 协议标记仍为 2.6.1。
- 四平台远端 CI 与本地包验证独立记录，原有现场未验证范围继续保留。详见 docs/v2.9.1-rc.3-validation.md。

## 2.9.1-rc.2: Evidence-driven accounting closure（2026-10-23）

- 修复子线程 Stop 早于终止记录时的临时读取上界：在后续自然停止/轮次事件预算内，按精确 child turn 观察结束；不靠计数相等提升完整度，不扩展已封存历史，不等待或要求模型继续。
- 生命周期使用独立的有界重读，不复制某个轮次的 token；每次最多复核两个相关 Worker。子轮次读取绑定 child turn，已确认的旧区间结束边界不被下一轮扩大。迟到旧采集不覆盖更新的完整生命周期快照。
- 主轮次 transcript I/O 移出短写锁，写入前重新核对旧记录；并发更新、中断和封存优先，不覆盖新记录。
- 新增有限内存的超长 JSONL 校验，仅对完整且结构有效的 event_msg/item_completed/CommandExecution 提取元数据。64 KiB 分块、16 MiB 单记录上限、深度/节点/键/时间/总读取预算并存；未知类型、损坏和不完整记录保持未知，不无限放大上限。
- Reader/cache 协议升级为 2.9.1-rc.2，旧缓存自动失效；usage/turn/outcome 账本 schema 和 hook 定义标记 2.6.1 保持不变。
- 新增只读 model_bindings 盘点与显式元数据比较，严格区分 configured/requested/observed 和 Router 决策来源。旧请求与旧观察一致不误报 Host 替换；AGENTS 中旧模型引用只提示语义复核，不自动改写。
- Hook 健康记录增加字段缺失/空值/非空状态与身份哈希；缺少历史 payload 不补造上下文、不排除分母。新增回归覆盖晚到终止、复用/中断、短锁冲突、超长记录及元数据隐私。
- 本候选不升级生产安装、不改生产账本或项目指令、不接入私有 App Server，不宣称 Desktop 实测或成本收益。验证详情见 docs/v2.9.1-rc.2-validation.md。

## 2.9.1-rc.1: Hook compatibility and observable lifecycle（2026-10-22）

- 保持默认四事件和既有 usage/turn 账本 schema；新增显式确认后启用的 Interrupt / SessionEnd。两者为 3 秒同步轻量 handler，不扫描用量/日志，不请求模型继续。
- Interrupt 单独记录精确身份并冻结既有轮次快照；SessionEnd 不猜 turn、不宣称任务成功。执行观察与用量完整度分别展示，未知值仍为未知。
- 新增无内容 handler receipts，按当前 scope/安装/产品版本区分 received / handled / failed / stale；diagnostics 不再只能盘点文件，但仍不把本地调用等同 Desktop 信任或执行证明。
- 统计开关与 silent / brief / detailed 自动摘要分离；已有显示设置保留，新开启默认 silent；自动 preview 使用 --respect-summary。
- 诊断盘点 JSON/内联 TOML 及用户/项目层；检测重复来源后拒绝叠加安装。正常警告/失败输出兼容 advisory 事件，不返回阻止/继续控制字段。
- 默认插件包保留四事件，六事件现场验收包须显式构建，不自动成为正式发布入口。新增专项测试与 bundled 六事件 smoke。
- 完整包、默认插件及六事件插件在 macOS ARM64 隔离环境复验；六事件插件覆盖启用前无写入、重复事件幂等、诊断与停用/回退。四平台工作流增加该变体的构建与 smoke，但默认发布资产集合不变。结果与未验证范围见 docs/v2.9.1-rc.1-validation.md。
- 本 RC 不宣称最新 Desktop marketplace 加载/信任/实际触发 PASS，不连接未验证的 Desktop 内部事件流，也不宣称相对 Host default 的节约收益。详见 docs/v2.9.1-hook-compatibility.md。

## 2.9.0: Stable（2026-10-05）

- 正式封板 v2.9 Reliability / Host Evidence / Benchmark 工具链。P0 的 request-vs-receipt 定价粒度、Native Shadow same-execution identity、短锁 usage collection 与只读 diagnostics 均进入 Stable。
- Host capability snapshot 与 app-server structured-event adapter 进入 Stable 的**证据接口**，不是当前 Desktop 能力承诺：缺少 exact backend + Host version 的真实 observation 时继续返回 `unknown`；不同来源冲突仍退回 unknown，不根据版本号猜 supported。
- capability-gated PTC 进入 Stable，但 `programmatic_tool_calling` 未经当前 Host/version 实证时始终 fallback 到 native/direct tools；write、approval、semantic judgment、citation/native-artifact boundary 继续保持 direct，不扩大 production authority。
- `benchmark_store` 与 8×3 fixed-workload comparison 作为观测/人工 review 工具发布。本 Stable **不宣称** Router 相对 Host default 的成功率、Token、延迟或成本提升，因此当前没有真实 frozen-workload rows 不构成未兑现的效率声明；未来任何比较性发布声明仍必须先有真实 Host benchmark evidence。
- RC.2 real-Host 验收观察到 fresh completion、同 Worker natural reuse 的 exact-cursor 增量账本、已 finalized 历史冻结、真实 interrupt terminal 状态以及 unknown usage 保持 null；未观察到 Desktop lifecycle/accounting regression。structured app-server event JSON 本机不可得的部分继续 `NOT VERIFIED`，不冒充 synthetic proof。
- RC.1/RC.2 staged upgrade preflight blocker 已在 RC.3 实机关闭：staging complete package 可只读识别另一 bundled 安装的四个 Router-managed hooks，不再误判路径或触发 cross-root interpreter-affinity；实际执行/configure 路径仍强制目标安装自己的 bundled interpreter。
- 四平台 Stable 发布门继续包含 exact source/Manifest/Arena、complete-package build + install/upgrade/hooks/full-tests、staged→installed upgrade-preflight 复现、native-plugin migration/rollback smoke 与 8 个归档 SHA256 聚合。Native plugin **真实 Desktop marketplace load/trust** 仍为未声明现场能力，自动 smoke 不冒充 Host loading 验证。
- `openai_decisions` 继续 fail-closed/network-inert；官方 endpoint/auth/request/response contract 未公开完整前不是 Stable blocker，也不会猜接口。

## 2.9.0-rc.3: Cross-root bundled preflight affinity（2026-10-05）

- 修复 RC.2 本机复验发现的第二层升级预检阻断：staged RC 进程在描述旧 bundled 安装的 expected hook handler 时，不再调用要求 `sys.executable` 必须属于目标 root 的执行期 runtime-affinity 校验，因此不会因 `complete packages must run their bundled interpreter` 在 Q5 JSON 生成前退出。
- `hook_handler()` 新增仅供只读描述路径使用的受限开关；默认行为保持严格，安装/写 hooks/正常执行仍会调用 `validate_runtime()` 并拒绝错误 bundled interpreter。预检只跳过“当前进程属于目标 root”这一执行期要求，生成的命令仍精确指向目标安装自己的 bundled Python 与 `runtime_dispatch.py`。
- 新增“staging interpreter + other bundled installed root”回归，同时断言默认 `hook_handler()` 在同一场景仍抛出 bundled-interpreter affinity 错误；既解决跨 root 盘点，也防止安全边界被顺带放宽。
- 四平台 complete-package smoke 现在会在已安装副本写入真实 Router-managed hooks 后，再从原 staging package 运行 `inspect_guided_install --install-mode upgrade --json`，直接断言 Q5 四事件完整且不 pending；以后该类 staged/installed 双 root 回归不再只依赖单元测试。
- RC.3 不改变 routing、Token accounting 数据模型、Host capability、PTC、Native authority、Decision provider 或 benchmark 规则。RC.2/RC.1 中未验证的 Host 证据继续保持 `unknown / NOT VERIFIED`。

## 2.9.0-rc.2: Staged upgrade preflight hook identity（2026-10-05）

- 修复 RC.1 本机验收发现的升级预检误报：从新 Release 的解压暂存目录运行 `inspect_guided_install --install-mode upgrade` 时，不再使用暂存包自身 `__file__` 生成唯一期望 handler，而是依据已检测到的现有完整安装目录生成 Router-managed hook identity。
- 现有 `token_accounting=on + main_and_subagents + hooks` 配置若四个 Router handlers 正确指向已安装副本，Q5 现在保持已满足，不再因为 staged/installed 路径不同而重复询问或误报 hooks 缺失。
- 严格 handler 比较仍保留：指向暂存副本、缺失、重复或其它不匹配的 Router-owned handlers 仍被视为 stale，需要重新审查；未放宽 owner-only 匹配，也不自动修改 hooks 或 Host trust。
- 新增正反两组 upgrade-preflight 回归；完整单元测试与 Router Arena 继续作为 RC 发布门槛。RC.2 不扩大 Native/PTC/Decision/benchmark authority，RC.1 中未验证的真实 Host evidence 继续保持 `unknown / NOT VERIFIED`。

## 2.9.0-rc.1: Reliability, native-host evidence and benchmark（2026-10-04）

- Route Economics 不再用整个 receipt interval 的累计输入直接判断 272K long-context 价格档位。单个 receipt 累计输入超过 272K 且缺少 request-level boundary 时，成本保持未知并记为 `incomplete_pricing_granularity`；Cost Review 不使用这类模糊金额生成候选。
- Native Host Shadow 新增 same-execution identity gate：只有 Router snapshot 明确绑定同一个 Agents API backend/session/turn/subagent 后，Token 才允许比较为 `consistent/divergent`；缺失或不匹配 identity 一律 `inconclusive`。
- 修复反复出现的并发 usage collection 时序问题：transcript 读取、解析与 disposable read-cache I/O 移出 0.4s usage-ledger 写锁；显式 transcript collect 不再获取冗余 pre-read ledger 锁，仅最终 reload/merge/write 持一次短锁；新增慢 reader、单锁断言与多进程压力回归。
- 新增默认只读 `router diagnostics`，统一汇总 runtime/package、有效配置、hooks 定义、usage/turn 已保存账本、插件 owner、Native Shadow 与 report 输出提示。配置存在不再被描述成 Host 已信任/已执行；无法证明的 Host loaded/trust/event execution 明确保持 `unverified`。
- P1 新增 version-bound Host capability evidence：`router host_capabilities show/record` 只记录 backend、Host version、能力名、supported/unsupported 和受限证据来源；默认 unknown，不根据版本号推断。不同来源冲突保持 unknown，record 必须显式确认，当前不自动改变生产路由。
- P1 增加当前 Codex app-server v2 结构化事件适配：只接受已核对的 `turn/started`、`turn/completed`、`thread/tokenUsage/updated` 与 `model/rerouted`。生命周期会丢弃 items/错误正文；thread total 与 last usage 明确分口径，后者不自动冒充可计价 request boundary。经显式 `host_capabilities record-event --confirm` 后，真实生命周期/usage 事件可作为当前 Host/version 的 capability evidence，但不会替换 rollout accounting 或提升 authority。
- P2 新增 capability-gated native execution policy：Execution Shape 仍由原 planner 决定；只有 `local_parallel_tools` 且当前 backend+Host version 已有 PTC supported 证据、stage 明确为多工具/只读/可预测控制流/结构化输出并且无需逐结果语义判断、审批、引用或原生 artifact 保真时，才推荐 `programmatic_tool_calling`。其它情况明确回退 direct/native tools。
- P2 新增固定 workload benchmark ledger：对 `host_default / router_luna_only / router_adaptive` 记录 success、Token、耗时、工具调用、Worker、重试、成本来源和证据覆盖。缺失指标保持 null；compare 只给人工 review evidence，不输出 winner，也不改变生产路由。
- P3 预留 `openai_decisions` shadow provider 标识，但当前官方公开资料仍不足以安全实现 endpoint/auth/request/response adapter；配置器拒绝启用，运行时遇到手写配置也只返回 `official_contract_unavailable`，不猜接口、不发网络请求。JEV/Laya/HTTP provider 边界保持原样。
- 本阶段不提升 Agents API、Decision Shadow 或 Cost Review authority，不启用自动 cost override，也不删除 rollout 兼容路径。
- RC.1 功能冻结：自动化 source gate、四平台完整包/插件包、迁移/回退 smoke 都是发布硬门槛；真实 Codex Desktop/App Server capability/event 仍需现场验收，未观察到的能力保持 unknown，不因为 RC 打包成功而升级为 supported。

## 2.8.3: Native plugin distribution (2026-10-03)

- 新增四平台本地 marketplace 插件包 `router-plugin-*`，与 `router-*` 完整包复用同一份 Core、profiles、账本语义及私有 Python；不新增 MCP 服务、常驻进程或第二套 Router。
- 插件默认不接管委派或 Token 统计。迁移前必须确认 upgrade/fresh、已通过 Host 原生安装和六项配置审查，并结束活跃任务；插件安装、长期授权和 hooks 信任相互独立。
- 新增 `plugin_control inspect/activate/deactivate/rollback`：完整性校验后备份旧 Skill，仅移除当前层 Router 托管 hooks，刷新托管 profiles；历史账本与用户配置不被迁移重写。支持哈希防覆盖回退，保留原始迁移备份。
- 原生 hooks 检查当前 root/fingerprint/作用域和旧 hooks/Skill 冲突；冲突时跳过本插件采集。off/manual 保持不采集，失败不阻断 Stop，不产生第二份账本。
- Release 同时校验并发布四个完整包、四个插件包和全部 SHA256。原生 Host 的 marketplace 可见性、实际加载和信任审查仍需本机验收；自动化合成事件测试不冒充实机通过。原完整包持续可用。
- 2.8.2 Sol 努力档位与所有既有权限/成本/Native authority 边界保持不变；仅在需要时另发 2.8.4，2.9 的专项重构未提前纳入。

## 2.8.2: Sol effort expansion (2026-10-03)

- 新增 `sol_medium` / `sol_max` profiles，精确模型仍为 `gpt-6.1-sol`。支持集合与默认自动候选、失败升级链分离。
- 默认 high/xhigh 路由不变；只有当前 Host medium 支持已验证时，`--sol-medium-supported` 才为原本需要 Sol 的 bounded/verifiable/medium-depth 局部设计启用 medium。独立复核、深度/高风险/高上下文任务不降档。
- max 仅显式用户指定；不进入自动校准、重试链或替代 Astra 最低能力。新档位 RoutePlan 要求当前 Host effort 证据，不支持时不静默回退。
- 保留旧高档 profiles、用户配置和历史精确 effort 记录。插件独立在 2.8.3；其余路线见 docs/v2.8-release-roadmap.md。

## 2.8.1 — Guided install flow（2026-10-03）

- 安装引导新增独立 Preflight：先只读检测目标位置是否已有 Agent Router；检测到旧安装时必须先选择 `upgrade` 或 `fresh`，未选择时安装器拒绝覆盖。
- `upgrade` 保留并迁移已有明确配置/账本，只补问缺失或过期项；`fresh` 重新走完整 6 项引导，但不会隐式删除历史账本、备份或其它用户文件。
- 核心 6 项顺序调整为：长期自动委派授权 → 自动路由模式 → 最大并发 SubAgent → Verified Outcome Calibration → Token 统计 → Default 模式结构化提问；每一项在盘点输出与文档中明确说明作用。
- Fresh 引导新增真实的显式关闭语义：`--delegation off` 只移除 Router 托管授权块，`--request-user-input disable` 显式关闭结构化提问；原有 `none` 继续表示“不修改当前设置”，保持旧调用兼容。
- Token Accounting 从原 Q6 调整为 Q5；并发设置从原 Q4 调整为 Q3。Decision Shadow、Agents API Shadow、Native authority readiness、Route Economics 与 Cost Review 继续属于 Advanced，不新增强制安装问题。
- 发布前验证：474 / 474 单元测试通过，Manifest 161 / 161、Router Arena PASS，macOS ARM64 complete portable fresh → upgrade smoke PASS；正式 Release workflow 仍会在 exact main commit 上重新执行四平台 portable build/smoke 与 SHA256 校验。

## 2.8.0 — Stable（2026-09-30）

- 正式发布 v2.8 Native Harness：保留 v2.7 planner/Execution Shape 语义，将 Host capability、Agents API lifecycle/usage 适配、read-only shadow transport、trace summary 与 authority-readiness 隔离在非权威 Host Backend 边界后。
- 新自动 Worker family 为 `gpt-6-luna → gpt-6.1-sol → gpt-6-astra`；历史 `gpt-6-sol` 仅保留读取兼容，不参与新的自动 route/calibration。
- Desktop 实机验收通过 fresh Worker completion、同一 Worker 自然 reuse、`baseline=exact_cursor`、complete incremental child snapshot、lifetime 差值一致及 Post-Stop historical freeze；真实 Host interrupt 通过 `running → interrupt request → interrupted terminal` 证据链，缺失 Worker usage 保持 unavailable/null。
- 原 interrupt Desktop session 后续已不可继续，因此严格 same-session next-turn isolation 保留为 `NOT VERIFIED`；其后 5 个 parent turn / 2 个其它 session 均未重新出现该 interrupted Worker，未发现跨 session 污染。该限制不扩大 Router authority，也不改写未知 usage。
- RC.2 修复 Route Economics `unknown != 0`：无可估算 attempt 时 `estimated_usd=null`、report 显示 `-`；有真实 receipt-bound 样本时仍返回数值估算。Cost Review 保持 shadow-only、`automatic_override=false`。
- Agents API backend 在 Stable 中仍为 explicit opt-in / read-only shadow，`authoritative=false`、`automatic_promotion=false`。默认 10 个 clean usage evidence + 3 个 resolved lifecycle evidence 继续作为未来 Native authority promotion 的人工评审门槛，而不是 v2.8 Desktop Stable 的 authority 声明。
- Stable 前 clean install `doctor --verify` PASS，指定可写目录的 report export PASS；Serena 曾向 immutable 安装目录写入 `.serena/**` 并被 doctor 正确判为 integrity mismatch，该外部工具污染已通过干净重装恢复，不加入完整性白名单。
- Stable release workflow 对最终 `main` commit 重新执行 Manifest、完整测试、Router Arena，以及 Windows x64/ARM64、macOS x64/ARM64 complete portable build/smoke 与 SHA256 校验后才发布。

## 2.8.0-rc.2 — Unknown Route Economics cost semantics（2026-09-30）

- 修复 RC.1 本地验收发现的 Route Economics 缺失值语义：当 `estimated_attempts == 0` 时，总计及单 route 的 `estimated_usd` 现在保持 `null`，不再用 `0.0` 表示“没有可估算样本”。
- `router report` 对未知 estimated token cost 显示 `-`，只有至少一个 receipt-bound attempt 成功估价时才显示 `$...` 数值；已知成本恰好为 0 的情况仍可合法显示 `$0.000000`。
- 新增空数据集、missing usage、incomplete usage 和 report unknown-cost 回归；不改变 pricing、route economics 估价公式、cost review、route_advisor、Execution Shape 或任何 production authority。

## 2.8.0-rc.1 — Native Harness release candidate（2026-09-30）

- 冻结 v2.8.0 RC 功能范围；RC.1 进入只修回归/发布阻断问题阶段。Stable 之前仍要求真实 Agents API Host shadow acceptance，不因 RC 发布而提升 Native authority。

- 新增 transport-free Host Backend adapter：保持 Codex Desktop 现有 rollout/hooks 路径，并加入实验性的 `agents_api` capability/usage/lifecycle 适配层；本阶段不发网络请求、不接管生产路由 authority。
- Execution Shape 可映射到 Host 原生执行原语：`local_serial → lead_tooling`，支持时 `local_parallel_tools → programmatic_tool_calling`，`subagent → native_multi_agent`；不改变 v2.7 planner 的 shape 决策。
- Native usage normalizer 保持 `unknown != 0`，只有 input/output 都已知时才可推导 total；取消/中断统一归入 interrupted 生命周期语义。
- 增加 Agents API public Turn/event/coordination-item contract adapter 与 `host_shadow`：native usage 只做 shadow compare；`interrupt_subagent_call` 仅作为请求证据，只有 turn `cancelled` 才确认 interrupted，completed/failed 等终态不会被历史 interrupt request 覆盖。
- 增加显式 opt-in 的 `host_transport` 只读采集器：每次调用必须 `--allow-network`，仅执行官方 Agents API GET，要求 `OpenAI-Beta: agents=v1`，远端仅允许 `api.openai.com`，API key 只从环境变量读取；session item 的消息/推理/命令正文在输出前过滤。`collect` 与 `shadow` 可用于真实 Host acceptance，但不修改 production ledger。
- 增加脱敏 `host-shadow.jsonl` acceptance ledger：`host_transport shadow --record` 只保存哈希 evidence key、一致/分歧/未知、可比较字段和 interrupt 终态，不保存 raw Host ID、token 数值、prompt/回复/工具正文；`router report` 读取每个 evidence 的最新观测展示 Native Host Shadow 统计，但不用于自动 calibration 或路由 authority。
- 增加 `host_transport trace-summary` 与脱敏 OTLP trace adapter：只汇总 trace/span 数、粗粒度 span 类别、status、duration 和重叠度，主动丢弃 attributes、trace/span ID、prompt/response/tool args/error message；trace 仅用于延迟/并行度 shadow observability，不作为 Token/accounting 来源。
- 增加只读 `host_transport readiness` authority-review gate：无需网络/API key，仅依据脱敏 `host-shadow.jsonl` 判断 usage/lifecycle 是否达到 `eligible_for_review`；默认要求 10 个干净一致 usage evidence 与 3 个已解析终态 lifecycle evidence，任一 divergence/inconclusive/truncated/invalid/unresolved interrupt 均保持 `not_ready`。该门槛只打开人工评审，不会自动提升 Native authority，`automatic_promotion` 固定为 false。
- P1 新增 Cost-aware Routing v2 Shadow Economics：`cost_estimator` 固定 `openai-standard-2026-09-30` Standard 文本 token 价格快照，支持 Luna / GPT-6.1 Sol / Astra 与历史 GPT-6 Sol、272K long-context 门槛；`route_economics` 只对 exact receipt interval 估价并按 route/outcome 聚合，缺 cache detail/receipt usage 保持未估价。`router report` 展示 receipt 覆盖与 estimated token cost；不包含 cache write/tool/regional/processing-tier 等不可恢复费用，不声称账单或反事实节省，也不改变 production routing。
- P1 增加 `cost_review` 人工候选门：只比较完全相同 task family + 六轴的安全 bucket；lower-capability route 默认需 3 个 exact-cost verified pass、零 verified_fail/partial，且观测平均 token cost ≤ 高能力路线的 75%（后者至少 2 个 exact-cost pass）才输出 `eligible_for_review`。任何结果都保持 `automatic_override=false`，`router report` 仅展示 comparable groups / candidate count，不自动修改 route_advisor。
- 新自动 Sol Worker 从 `gpt-6-sol` 迁移到 `gpt-6.1-sol`；旧 `gpt-6-sol` 仅保留历史 outcome/usage/Lead identity 兼容，不参与新的自动 route/calibration。

## 2.7.0 — Stable（2026-09-23）

- 正式发布 v2.7 Core：在选择 Worker 模型前先选择最低成本且足够的 Execution Shape，支持 `local_serial / local_parallel_tools / subagent`，在 Decision Engine/Jev 完全关闭时仍生效。
- 自动 Worker family 使用 `gpt-6-luna / gpt-6-sol / gpt-6-astra`；主 Agent 始终保持用户选择，不被 Router 静默替换。
- Materialization Gate、Runtime Health Lease、Router Arena、fixed-seed planner fuzz、planning telemetry/reporting 与可选 Decision Shadow 均完成稳定版收口；Decision Shadow 继续非权威、fail-open、默认关闭。
- Token accounting 完成跨真实 parent turn 的 Completed Worker reuse 支持：exact child cursor/end boundary、paginated inherited SessionMeta、receipt interval、late Stop ownership 与 historical freeze 均保持 fail-safe。
- 兼容当前 Codex MultiAgentV2 parent activity 持久化格式 `event_msg → item_completed → SubAgentActivity`，同时保留 legacy `response_item/sub_agent_activity`；只有 Started/Interacted 建立当前-turn ownership，Completed-only 不会误计旧 Worker。
- RC.4 最终真实 Host A→B→C 验收 PASS：同一 Luna Worker 自然复用，Turn B `baseline=exact_cursor`、exact end boundary 与 complete child snapshot 成立，snapshot 总量 36,406，且等于 Worker lifetime 从 102,095 增至 138,501 的新增区间；Turn A 历史 interval/boundary/child identity 均保持冻结。
- macOS/Windows x64/ARM64 complete package、随包 CPython、安装/升级/hooks/完整测试、Router Arena 与 Manifest 由正式发布 workflow 对最终稳定版 commit 重新验证后才允许创建 immutable release。
- 不声称固定 Token/配额节省比例；缺失/不可证明的统计继续保持 unknown/null，不补 0。

## 2.7.0-rc.4 — MultiAgentV2 activity compatibility（2026-09-23）

- 修复当前 Codex MultiAgentV2 parent rollout 的 SubAgent activity 解析：Host 现在把 `Interacted/Completed` 持久化为 `event_msg → item_completed → TurnItem::SubAgentActivity`，而旧 Router 仅识别历史 `response_item → sub_agent_activity`，导致 Host UI 可见 follow-up activity、Router 却无法把 reused Worker 归入当前 parent turn。
- usage reader 现在同时兼容 legacy 与 MultiAgentV2 两种持久化形状；只有 `Started/Interacted` 会建立当前-turn ownership，`Completed`-only 仍不会把历史 Worker 误计入新 turn。
- 因此 Completed Worker follow-up 即使 child Stop 到达时 parent activity 尚未 flush，也可在 parent Stop 或下一真实 `UserPromptSubmit` 的 sealed recheck 中识别 V2 `Interacted`，使用已冻结 exact child cursor/end boundary 生成本轮 child interval snapshot。
- 新增与真实 RC.3 Stage C 失败同构的回归：child Stop 先到、parent Stop 时仍无 activity/snapshot、V2 activity 随后落盘、下一真实 user turn 复核必须恢复 exact interval；Turn A 历史保持冻结。
- 保留 RC.3 Windows lock-directory contention 修复，以及 RC.2 paginated SessionMeta、late-stop ownership、receipt interval 和 unknown/null 安全语义。
- 不改变 Execution Shape、GPT-6 路由、Materialization Gate、Runtime Health、Decision Shadow 或模型选择策略。

## 2.7.0-rc.3 — Completed Worker follow-up lifecycle（2026-09-23）

- 修复当前 Codex `followup_task` 复用 Completed Worker 时不再次触发 `SubagentStart` 的生命周期兼容：Router 不再要求复用 child 必须先被 start hook 标记 active。
- 对无新 `SubagentStart` 的复用，只允许当前 `started` parent turn 在已有 exact child cursor、非 fresh Worker、且 parent rollout 当前 turn 已出现该 Worker 的结构化 `Interacted` activity 时认领后续 `SubagentStop`。
- 真实 `SubagentStop.turn_id` 随后写回本轮 `child_turn_id` 与 end boundary；parent Stop 可据此生成本轮 child interval snapshot。
- 历史 stopped/sealed turn 仍必须依赖已保存的 exact `child_turn_id` 才允许 late-stop recovery；RC.2 的跨 turn 污染保护不放宽。
- 新增回归完整模拟：Turn A 正常 spawn/stop → Turn B `followup_task` 复用同一 Completed Worker、无 SubagentStart、parent Interacted、child SubagentStop → Turn B 只统计 exact cursor 后新增 interval，Turn A 保持冻结。
- Windows portable 并发回归暴露目录锁竞态：同一 lock directory 已由其它进程持有时，Windows 可能返回 `PermissionError / WinError 5` 而非 `FileExistsError`；RC.3 仅在锁目录确实存在且非 symlink 时按既有 busy/retry 语义处理，真实权限拒绝仍向上抛出。
- 不改变 Execution Shape、GPT-6 路由、Materialization Gate、Runtime Health、Decision Shadow、receipt interval 或 conservative unknown/null 原则。

## 2.7.0-rc.2 — Cross-turn accounting compatibility（2026-09-23）

- 修复当前 Codex paginated SubAgent rollout 的继承历史兼容：child canonical `SessionMeta` 之后、`subagent_history_start_ordinal` 之前出现的父线程 inherited `SessionMeta` 不再误报 `conflicting_session_headers`；own-history 边界后的冲突 header 仍 fail-closed。
- `SubagentStart/SubagentStop` 现在把 child hook `turn_id` 作为 late-stop ownership 证据；stopped/sealed 历史 parent turn 只有在 child turn 精确匹配时才允许补 end boundary，避免后续复用 Worker 的 EOF 被回填到旧 turn。
- 修复 `route_advisor finalize` 的返回视图：usage refresh 可以更新 Worker lifetime，但 finalize JSON 重新读取 frozen receipt binding，返回 per-attempt interval，不再出现“持久化 interval、响应 lifetime”的口径不一致。
- `turn_usage stats --json` 新增脱敏 `child_boundaries` 诊断，只暴露 child turn identity、baseline 类型、end boundary 是否已知与 active 状态；不暴露 cursor offset/hash、transcript 路径或正文。
- RC.1 的 Sol Lead H3 fresh-wave 已在真实 Host PASS，不重复测试；RC.2 stable gate 只重测跨两个真实用户 parent turns 的同 Worker reuse / frozen-boundary 路径。
- 不改变 Execution Shape、GPT-6 路由、Materialization Gate、Runtime Health、Decision Shadow authority、planning fallback 或 Token accounting 的保守 unknown/null 原则。

## 2.7.0-rc.1 — Stable release candidate（2026-09-23）

- 功能冻结：RC 不新增路由、Execution Shape、Materialization、Decision Shadow 或 accounting 功能，仅做 stable 发布收口与最后真实 Host 验收。
- 继承 alpha.4 已通过的安装/升级、planning fallback、read-only preview、真实 Stop persistence、GPT-6 Worker family、receipt interval 与项目归属修复。
- stable 前只保留两项真实 Host 门槛：Sol Lead 的 H3 fresh-wave Materialization/Runtime Health 闭环，以及跨 turn 复用同一 Worker 时 parent/child frozen boundary 的正常路径。
- 删除 alpha.3/alpha.4 一次性发布 workflow；RC 使用独立一次性 pre-release workflow，正式 `release.yml` 继续只允许 main 上的纯 `X.Y.Z` 版本。
- 正式发布 workflow 与 Alpha/RC 门禁对齐，加入 Router Arena；四平台 portable build/smoke 仍为发布前必过项。
- Decision Shadow 继续保持 optional / experimental / off by default，不作为 Core stable 发布阻断项。

## 2.7.0-alpha.4 — Read-only turn preview（2026-09-23）

- 修复真实 Host 已写入 turn ledger、但本地 Agent 对 `${CODEX_HOME}/state` 只有读取权限时，`turn_usage preview` 因尝试创建写锁而误报 `ledger_unavailable` 的问题。
- `preview` 现在只在内存中刷新当前 active turn：不获取 turn-ledger 写锁、不持久化 preview 快照、不改变 phase；Host 的 Stop/collect/refresh 持久化路径保持原有锁与边界语义。
- transcript 解析仍保持显式 locator、固定 scope、读取预算和 fail-safe unknown/partial；可选 usage read-cache 写入失败继续只是优化失败，不影响 preview 结果。
- 新增回归测试：模拟 turn-ledger 写锁直接抛出 PermissionError，preview 仍必须读出本轮已知 Token，且调用前后 turn ledger 字节完全一致。
- 本轮不改变 Execution Shape、Materialization Gate、GPT-6 Worker family、planning fallback、Stop-only recovery、Decision Shadow 或 receipt accounting 语义。

## 2.7.0-alpha.3 — Stop recovery + planning telemetry fallback（2026-09-23）

- 修复真实 Host 未留下可用 `UserPromptSubmit` begin 时的 parent turn 统计：首个 Stop-only turn 只登记 `main_turn_baseline_missing` / unknown 并保存精确 end boundary，不再将 session lifetime 冒充本轮。
- 后续同一 transcript locator 的 Stop-only turn 可使用上一轮已冻结 end boundary 作为起点；复用 child 也仅复用上一轮精确 child end cursor，继续禁止跨轮累计污染。
- 修复受限 Host 无法写 `${CODEX_HOME}/state/.../planning.jsonl` 时的 planning telemetry：项目计划可 fallback 到 `<project>/.codex/codex-luna-subagent-router/state/planning.jsonl`，生产计划继续 fail-open 不变。
- `router report --project-root` 现在会合并 default + project fallback planning observations，并按 `plan_id` 去重；lock failure 不通过 fallback 掩盖。
- 修复 report 调用链未把 project root 传入 planning collection 的问题。
- 本轮不改变 Execution Shape、Materialization Gate、GPT-6 Worker family、Decision Shadow authority 或 receipt accounting semantics；目标是收口 alpha.2 Host 验收暴露的 parent turn registration 与 planning telemetry 权限/路径问题。
- 发布工作流会在创建 immutable pre-release 前重新执行 Manifest 校验、全量单测、Router Arena 与四平台 portable build/smoke。

## 2.7.0-alpha.2 — GPT-6 Worker migration + Host accounting fixes（2026-09-23）

- 自动 Worker runtime IDs 更新为 `gpt-6-luna / gpt-6-sol / gpt-6-astra`；保留现有 Luna 五档、Sol high/xhigh、Astra high/xhigh/max 语义，不改变三层成本优先策略。
- 历史 `gpt-5.6-luna / gpt-5.6-sol` outcome 继续可读与可展示，但不参与当前 GPT-6 calibration、sample threshold 或新 receipt 路由。
- 修复同一 Materialized Worker 顺序复用时的 receipt interval 统计：第二个 receipt 只统计新增区间，不再把累计 lifetime 冒充本次任务成本。
- 新增独立 receipt binding journal，并保留旧单 `receipt_id` usage 账本读取兼容；旧数据缺少冻结 baseline 时 fail-safe 为 `receipt_baseline_missing`，不猜 Token。
- 修复 project report 对 child CWD 的依赖：优先使用 outcome receipt 的固定 project scope 归属 Worker，避免真实 Worker 在项目报告中被遗漏。
- 新增跨 turn 缺失 baseline 回归保护：旧 sealed turn 不会吸收新 turn 的累计 child lifetime；未知仍保持 unknown，不补 0。
- planning telemetry 写入失败新增稳定 reason code：`permission_denied / state_unavailable / lock_failed / io_error / invalid_observation / unknown`，继续 fail-open 且不记录本机路径。
- README、README.en、v2.7 专项 README、Host Acceptance、RoutePlan/eval/profile/tests 已同步 GPT-6 Worker family；`v2.7.0-alpha.1` 明确保留为迁移前历史对照包。
- 发布候选已通过 Linux/macOS/Windows CI、Router Arena、5000-case fuzz、完整 Manifest，以及 macOS/Windows x64/ARM64 Portable Runtime。


## 2.7.0 development baseline（历史记录）

- 自动 Worker 路由从 `gpt-5.6-luna / gpt-5.6-sol` 迁移到 `gpt-6-luna / gpt-6-sol`；Astra 保持 `gpt-6-astra`。
- Luna 继续使用 low/medium/high/xhigh/max 五档，Sol 继续使用 high/xhigh；本轮不改变三层能力策略与 effort 选择语义。
- 新 route/profile/RoutePlan/eval 只生成 GPT-6 Sol/Luna；旧 v2.6.x outcome/usage 记录中的 GPT-5.6 model ID 继续可读，但不重新进入自动 Worker 候选。
- 旧 `gpt-5.6` Sol alias 仅保留为迁移/拒绝边界，不用于新自动 spawn。


## 2.6.7 — 主动委派机会扫描（2026-09-20）

- 在复杂、多阶段、跨模块任务得出 `lead_only` 前新增 Delegation Opportunity Scan：主动寻找 evidence/scout、独立 sibling、第二条根因分析路径、独立 verifier 与 context-isolation 五类可独立拥有的工作单元。
- 将委派门槛从“明显收益”收敛为“正的边际净收益”，明确 Worker startup、上下文复制与 Lead 集成成本已经计入比较；“Lead 自己能做”不再是充分的 `lead_only` 理由。
- `route_advisor recommend` 新增 `delegation_trigger` / `lead_only_reason`，让委派与不委派都可审计。
- planner 对无依赖、无读写冲突的同层 sibling 增加并行所有权收益：即使单个 sibling 单独看是 same-tier `lead_only`，整组规划也可下放并同波执行。
- 保留 micro、关键路径、不可交接上下文、权限/外部副作用、并发上限和“一个 Worker 足够就不多开”等成本保护，不引入 Worker 配额。


## 2.6.6 — Visualize 文档与 SubAgent Token 边界隔离（2026-09-18）

- README 中英文新增 **@Visualize** 配合用法，提供数据简报 Dashboard、Token/缓存趋势、RoutePlan/Worker DAG 和路由决策解释四组可直接复制的提示词；Agent Router 继续作为路由与统计事实来源，Visualize 只负责展示。
- 修复多 SubAgent 同轮统计的 sibling 污染：正常 `SubagentStop` 现在立即把精确 child locator 与 end boundary 同步进 parent turn。
- 当 parent turn 在正常 `Stop` 前被封存时，可从精确 `parent_id + agent_id + scope` usage 记录补回缺失 child locator/end boundary，不再因为另一个 child 缺失 `SubagentStop` 而连带破坏健康 sibling。
- 若健康 child 的 `SubagentStop` 晚于 parent turn seal，只恢复该精确 child 的 snapshot；其他 sibling 保持各自状态，已知 Token 继续独立汇总。
- 本版**不**实现 Interrupted Worker Recovery；被中断 child 自身的恢复机制仍保持后续独立设计。

## 2.6.5 — Agent Router 触发与 Hook 展示收口（2026-09-18）

- UI 与当前用户文档统一使用 **Agent Router** 展示名；稳定 Skill ID 继续保持 `$codex-luna-subagent-router`，目录、state 路径、环境变量和托管 marker 不改名。
- 强化长期自动委派授权：每轮先评估是否值得委派；成本净收益、capability gap 或独立验证收益满足条件时自动调用 canonical Skill ID，无需用户再次点名 Agent Router。
- 安装盘点不再只检查 `AGENTS.md` 托管 marker；现在识别 current / stale / malformed，旧授权块或损坏块会重新触发 Q2 刷新，同时保留用户其它 AGENTS 内容。
- 精简主 Agent `Stop` Token 面板：增加空行，使用“输入（缓存/命中率）· 输出”格式；主面板继续汇总安全关联的 SubAgent 与本轮合计，详细诊断留在 stats/diagnostics。
- 同步精简 `SubagentStop`：单个 Worker 仅显示模型与“输入（缓存/命中率）· 输出”；主/子 Hook 共用同一格式函数，避免后续展示漂移。
- README 中英文重排为“主要能力 → 快速开始”，优先推荐 Codex/Agent 自动安装升级，再提供完整手动下载、校验与安装流程。

## 2.6.4 — 版本来源单一化（2026-09-17）

- 修复 v2.6.3 实际安装包中 `router report` 仍显示 `Router v2.6.2` 的问题。
- 移除 outcome/report 链路中的产品版本硬编码；`VERSION` 成为 Router 产品版本的唯一来源，report、route advisor、outcome 与 receipt 元数据统一读取该值。
- 保留旧 outcome/receipt 的兼容读取，不重写历史记录；新记录使用当前安装版本。
- `turn_usage preview` 在没有 active turn 时继续按既有设计不生成额外 token 摘要。

## 2.6.3 — Evidence reuse（2026-09-17）

- 在 Task Packet 中新增唯一的 `## Evidence reuse` 协议：Lead 可把已确认事实/关系、证据位置、已覆盖探索、证据缺口与 `do_not_repeat` 以最小 Evidence Packet 交给 Worker。
- fresh Worker 与证据复用解耦；fresh Worker 也可复用有效证据，复用旧 Worker 也必须接收已变化的证据。
- 只有证据不足、过期、冲突、不可验证或明确要求独立复核时才重复探索；`do_not_repeat` 不得阻止验收所需的新验证。
- 避免双重约定：Task Packet 负责字段与失效规则，生命周期仅说明线程复用关系，Skill/README 只引用行为。

## 2.6.2 — 一键数据简报（2026-09-17）

- 仅新增一个用户命令 `bin/router report`；不改变路由、hooks、token 采集、refresh、outcome 或账本格式。
- 只读复用 `route_advisor stats`、`token_usage stats`、`turn_usage stats` 的现有统计逻辑，一次生成格式化 Markdown 简报。
- 同时导出保留原始整数/嵌套结构的 `data.json` 和适合 Excel/Numbers/脚本的 UTF-8 BOM `data.csv`；JSON 去除本机 ledger 绝对路径。
- 默认输出到 `${CODEX_HOME}/state/codex-luna-subagent-router/reports/`，支持当前项目、明确项目、global 或 all-scopes；每次生成独立目录，不覆盖旧报告。
- 报告不会自动 refresh、不会扫描未登记 rollout、不会把 partial/unavailable 补成 0，也不导出 prompt/回复/源码/原始日志行。

## 2.6.1 — 用量恢复与诊断（2026-09-16）

- 保留未刷盘日志 locator，精确区分路径/轮次/预算错误；数字解析缓存支持有界续读，不保存正文，不把预算耗尽伪装成边界不存在。
- 同身份同继承边界的重复 session_meta 仅作信息；冲突头、计数缺口与身份不明仍拒绝猜测。
- 新增主/子 refresh 和显式 sealed 复核；冻结历史 child 终点，避免后续复用污染；下一自然请求短预算复核前轮，无后台进程/轮询/模型续写。
- stats 保持只读并展示时间、scope、阶段、reader 来源；preview 新增结构化错误与 JSON；无关联 child 的合计不显示完整。
- 兼容旧账本读取、保留质量 outcome 和信任边界；hook 定义升为 2.6.1，仍需第 6 项审查。未提供原始用户 rollout，自动化回归不代替真实 Desktop 验收。

## 2.6.0 — 便携 Python 运行环境（未发布）

- 新增 Windows x64/ARM64、macOS Intel/Apple Silicon 完整包，内置固定 CPython 3.13.15；源码 Git 不保存大型运行时二进制。
- 新增统一启动器、只读 doctor 与全包完整性验证；不依赖系统 Python/PATH，不在 hooks 中下载依赖。
- 原生安装入口与暂存/回滚升级；保留用户配置、无关 profiles 与历史账本；旧 hook 私有解释器迁移仍由第 6 项确认与客户端审查信任。
- 上游来源/SHA256/许可证固定，四平台用实际随包解释器验证；README 保留 Agent 提示词安装为推荐路径。
- 路由模型、并发语义及 token 读取口径不变，不声称修复历史日志解析缺口。

## 2.5.5 — 2026-09-16

- Q4 改为 Host-first / schema-aware：Router 运行时依赖当前 Codex Host/Core，不把 PATH 中的 `codex` CLI 当必需组件或 Desktop schema 的唯一权威。
- `configure_subagent_limit.py` 新增 `--schema auto|canonical|portable`；0.154.0 canonical 使用 `[agents].max_concurrent_threads_per_session = N`，Host schema 未知时用 CLI-independent portable 表示兼容已验证的 0.142.1 / 0.154.0 V1/V2 语义。
- portable 配置统一把用户选择解释为“不含主 Agent 的同时 SubAgent 数”：`agents.max_threads = N` + 旧 V2 internal `features.multi_agent_v2.max_concurrent_threads_per_session = N+1`。
- `inspect_guided_install.py` 与 planner 共用有效并发语义，识别 canonical / portable / 显式 legacy V2；旧单后端且 Host 不明时保持 Q4 pending，冲突配置拒绝猜测。
- CLI 降级为可选诊断器；安装/升级、路由、native SubAgent、hooks、rollout 与本地统计不要求外部 `codex` 进程。

## 2.5.4 — 2026-09-16

- 修复主/子 token 本轮关联：不再假设父子 turn_id 相同，改用父 transcript 中 Started/Interacted activity 的真实 child ID；旧 Completed activity 不误计新轮次。
- 新增 `turn_usage.py preview`，允许 Lead 在最终正文前附“截至最终回复前”主/子 token 摘要；Stop 仍保存更晚快照，不触发额外模型轮次。
- `non_usage_counter` 在计数连续时仅作为已排除信息，不再单独把终止快照降为 partial；真实缺口/基线/未终止状态继续保留。
- 明确并发 3 是 PendingInit/Running 的同时上限，不是累计创建总数；planner CLI 强制显式传 `--open-workers`，Completed 历史不扣并发槽位。
- 新增运行时错误分类和条件复用规则：thread limit 与 server overload 分开；同工作流且模型/强度满足要求的 Completed Worker 可 follow-up 复用，只统计新增区间。

## 2.5.3 — 2026-09-15

- 用量标签优先观察模型/强度，未知或多路由不猜；partial 展示具体原因，修复合计无条件 partial。
- 非用量计数不清空有效基线，保留缺口检查与旧历史；不从统计摘要伪造缺失用量。
- 新增 turn_usage.py：UserPromptSubmit/Stop 的精确 session/turn、本轮游标与数字快照；主子线程分别取本轮新增、幂等结算、跨轮封存、缺失降级，不触发额外模型轮次。
- 第 6 项统一主子统计；旧 on 扩展范围明确询问，不自授 hooks 信任。新增只读 inspect_guided_install.py，适用的缺失选项必须问，保留明确 off。
- 原 Luna/Sol/Astra 路由与并发规则不变；新增跨轮、基线、标签、安装和隐私回归，更新中英 README、安装指南与完整 Manifest。

## 2.5.2 — 2026-09-14

- 新增独立 token_accounting on/off，缺失默认 off；两种路由和关闭证据校准的场景都可使用。
- 支持经用户审查信任的 SubagentStart/SubagentStop，子线程只读采集；失败不阻塞停止，也不要求额外模型轮次。
- 总量/输入/输入中的缓存命中/输出使用原数、k/m/b；JSON 保留原始整数与推理输出子项，未知为 null，不重复累加缓存或推理。
- 受限 rollout 与手动 App Server 事件文件适配，按真实 child 身份及继承边界归属，累计去重；缺失基线、重置、未刷盘和格式不支持均明确降级。
- 独立 usage.jsonl 最新快照、scope/父会话/child 筛选、字段覆盖统计；以 receipt 显式关联 finalize，不改质量 outcome，不丢失失败任务用量。
- 第 6 个安装选项及安全 hook 合并、备份/异常回滚、短 timeout、版本变更重新审查；不触碰信任数据库或平台权限。
- 完整包刷新新脚本，补齐文档与合成数据测试；保留 v2.5.1 原有路由、并发、采集与全部回归。

## 2.5.1 — 2026-09-14

- 新增 begin/finalize 回执：派遣前固化 metadata/scope，结算幂等，重复不放大样本，冲突报错；pending 可观察。记录失败不阻塞 stop/close。
- Git 顶层自动 scope、显式非 Git 项目根和 global-scope；finalize 不依赖后续 cwd，不猜测迁移旧 global 行。
- 新增 stats（无需六轴）：分布、最后写入、pending、旧/坏/重复数据、稀疏 bucket、可用建议与样本缺口。
- 未知身份、环境阻塞、取消、early stop、Lead 实质返工记录 partial；请求 profile 不等于观察身份。
- B 层历史仅同 scope/六轴/policy、5 个唯一回执和 2 个 family，在安全场景同模型下降一个 effort 档，不跨模型；保留 A 层与失败否决。
- 新增 plan：整组 sibling 一次评估，同类一致路由、显式 batch、独立任务同波先创建后 wait；依赖/读写冲突分波，Lead 保留任务需要具体原因。
- 不强制开满或混用模型；普通任务保留 Luna，复杂因果工作仍评估 Sol；保持 Luna/Sol/Astra、两种模式、两次 attempt 与精确绑定边界。
- 补充双语 README、安装指引、Astra 提示、生命周期、采集/规划文档与 44 项新增测试。
- 无引擎 hook；不能统计完全未登记的 Worker，不能将可用建议视为已发生覆盖或实测费用节省。


- 合入完整仓库后补齐渐进披露契约、依赖收缩循环、Lead/运行中任务读写冲突、重复派遣与用户/项目容量检查；回执结算与登记共用锁。

## 2.5.0 — 2026-09-09

- Adaptive 新增本地确定性 `scripts/route_advisor.py`：Lead 只提供非敏感 task family 与 `task_kind / task_scope / reasoning_depth / verifiability / failure_cost / context_volume` 六轴，Advisor 零模型调用、零网络调用地给出 `lead_only | delegate`、model、effort、profile、minimum capability 与 route direction。
- 三层自动模型继续保持 **Luna → `gpt-5.6-sol` → Astra**；Terra 不重新进入自动候选。Advisor 不可用或输入无效时回退现有静态三层 policy，不用更贵模型掩盖路由工具故障。
- 新增 Verified Outcome Registry，默认 `$CODEX_HOME/state/codex-luna-subagent-router/outcomes.jsonl`；项目场景只保存项目路径 hash scope，不保存真实路径。
- Registry 只允许受控 metadata，不保存 prompt、用户正文、Worker 回复、源码、文件内容、完整日志、账号或密钥；verification summary 必须为单行且最多 200 字符。
- 新增 `evidence_calibration = off | conservative`。缺失按 `off`；只有 Adaptive + conservative 才读写历史，因此旧 v2.4.1 routing.json 升级后不会静默改变路由行为。
- Conservative history：同 model 降 effort 至少 2 次同类 verified pass；跨 tier downshift 至少 3 次，且仅限可验证、非 high failure cost、非 architecture；任一 verified failure 阻止对应 cheaper combo。
- 静态首选 model/effort 已有 verified failure 时可沿 bundled route 做 bounded escalation；自动 escalation 链耗尽则 `lead_only`，不发明未声明第三路径；`partial` 不参与自动 downshift。
- 新增 `scripts/configure_evidence_calibration.py`，作为第 5 个 Adaptive 引导配置项，安全、幂等地合并 evidence calibration 字段并保留 routing.json 其它字段。
- 新增 `test_route_advisor.py`、`test_configure_evidence_calibration.py`、`test_evidence_calibrated_policy.py` 与配套 eval，覆盖 Luna→Sol、Astra 高风险路由、同层/跨层 verified history、failure escalation、registry privacy 与安装契约。
- 新增 `docs/v2.5.0-evidence-calibrated-routing.md`；中英文 README、安装引导、验收文档和 installer 同步升级至 v2.5.0。

## 2.4.1 — 2026-09-09

- `adaptive` 自动模型从 Luna / Terra / Sol / Astra 收敛为 **Luna / Sol / Astra** 三层：Luna=极致经济、Sol=中等能力、Astra=专家能力。
- 普通 scan/read-heavy/大文件归纳不再因为文件数量自动升级 Terra，优先由 Luna 使用合适 reasoning；只有非局部因果、高歧义或高失败代价才进入 Sol/Astra。
- Terra 不再进入新 Skill 的自动候选、示例、eval、README、安装引导或 bundled profiles；validator 仅为旧 RoutePlan 2.0/2.1 保留 Terra legacy 解析兼容。
- `install.sh` 升级时清理本 Skill 历史托管的 `terra-medium.toml` / `terra-high.toml`，不影响其它用户自定义 profiles。
- 新增跨层 effort 下限：当前模型已到 `max` 仍需向上一层时，目标 Worker reasoning 至少 `medium`；现有 Sol/Astra bundled profiles 从 `high` 起，天然满足。
- 示例 RoutePlan 改为 Luna Max Lead 的 Luna read-heavy Worker + Sol capability-gap Worker，不再包含 Terra。
- eval 增加三层候选、read-heavy stays Luna、Luna Max→Sol、Sol Max→Astra 与跨层 effort floor 场景。
- 新增 `test_three_tier_routing.py`，锁定三层策略、Terra 退役、installer 清理和 max upward effort floor。
- 新增 `docs/v2.4.1-three-tier-routing.md`，README/安装引导/验收文档同步升级至 v2.4.1。

## 2.4.0 — 2026-09-09

- `adaptive` 新增前置 **Capability Gap Gate**：低阶 Lead 在 `lead_only` 前先判断子任务最低能力，不能仅因 Lead 更便宜就跳过必要的高阶 Worker。
- 明确能力层级 `luna < terra < sol < astra`，并把大型 read-heavy、跨模块因果、race / concurrency / lifecycle / ordering、多竞争假设、架构级高失败代价审查等客观信号映射到最低能力层级。
- 明确 `Luna max` 仍属于 Luna tier；reasoning effort 提高不能替代模型 capability tier。
- 明显 capability gap 禁止牺牲性低价试错；默认直接评估 1 个最低足够的更高阶 Worker，并保持高级 Worker 子目标窄而高价值。
- RoutePlan 新生成格式升级至 schema 2.1，新增根级 `lead_model` / `lead_reasoning_effort` 和 Worker `minimum_capability` / `capability_gap_reason`；validator 继续兼容旧 2.0。
- validator 可验证 Worker model tier 不低于 `minimum_capability`，并在 notice 中根据 Lead / Worker 自动显示 `up / down / same` 路由方向。
- 示例 RoutePlan 改为 Luna Max Lead 向上路由 Terra / Sol，新增 Luna→Terra、Luna→Sol/Astra、Terra→Sol、Sol/Astra→低阶模型和禁止 Luna probe 的专门 eval / 单元测试。
- README、安装引导、验收文档与 `install.sh` 同步说明 capability-gap 双门路由。

## 2.3.1 — 2026-09-08

- 修复 Codex SubAgent runtime 对 Sol 模型 ID 的兼容问题：bundled `sol_high` / `sol_xhigh` profile 从 `gpt-5.6` alias 改为显式 `gpt-5.6-sol`。
- Adaptive RoutePlan、validator、示例和 eval 统一把 `gpt-5.6-sol` 作为 Sol 的 canonical automatic route；无后缀 `gpt-5.6` 不再作为自动 built-in Worker 模型。
- 根 `SKILL.md`、routing policy、安装指引和中英文 README 同步说明：`gpt-5.6` 是公开 API alias，但部分 Codex SubAgent Surface 会按账号可用模型列表拒绝 alias，因此自动 spawn 必须使用显式 runtime ID。
- 新增 Sol runtime ID 回归测试，锁定 profile、RoutePlan 与 validator 的一致性，避免未来重新引入 alias。

## 2.3.0 — 2026-09-07

- 基于 OpenAI 当前 Subagents 官方实践，新增 `docs/v2.3.0-agent-communication-lifecycle-p0.md`，落地 Agent 通信与生命周期 P0 设计、范围和验收标准。
- 全部 Luna / Terra / Sol / Astra bundled Worker profile 统一使用 human-readable、proper-spacing、decision-useful-only 的精简回传协议，并继续保持 `< 950 bytes` instruction budget。
- 默认 Worker 结果只强制 `TASK_ACK / STATUS / RESULT`；`EVIDENCE / VALIDATION / RISK` 仅在有有效内容时输出，默认软预算约 200 个英文单词或等量中文。
- Task packet 明确作为人类可读 Agent 间消息：禁止 minified JSON、去空格或难读拼接，继续坚持 minimal-sufficient 上下文。
- Lead synthesis 改为去重整合 Worker 证据，不原样转贴 Worker 回复、日志、命令输出或内部过程。
- 同一 wave 等待所有仍必要 Worker 后统一 synthesis；决定性证据出现且某 Worker 新增信息价值低于继续运行成本时，可 early stop 并 close。
- Worker 结果采纳且无需 steering 后关闭 thread；retry 前先 stop/close 旧 attempt，再使用新 `task_id` 与 fresh Worker。
- Astra 专属 guidance 改为复用公共 Worker 通信契约，避免维护重复结果模板。

## 2.2.0 — 2026-09-07

- 安装向导新增第 4 项：询问同一会话最大并发 SubAgent 数量（不含主 Agent）。
- 按 OpenAI 当前公开配置使用 `[agents].max_concurrent_threads_per_session`；未设置时保持 Codex 默认，官方公开 schema 当前只要求整数 `>= 1`，未公布绝对硬上限。
- 新增 `scripts/configure_subagent_limit.py`，安全合并用户级 `config.toml`，保留其他配置并把旧别名 `agents.max_threads` 迁移到当前公开键。
- 推荐并发值为 3；本 Skill 单波仍默认最多 3 个 Worker。若 Codex 配置为 1 或 2，则 Router 同步收紧有效单波上限；设置高于 3 不会自动放宽本 Skill 的成本保护。
- README、安装脚本、配置示例与路由文档同步补充并发限制说明及官方文档入口。
- 新增并发配置脚本测试，覆盖创建、更新、旧键迁移、dotted key、dry-run 与异常配置保护。

## 2.1.3 — 2026-09-07

- README 中英文版新增 `luna_only` 与 `adaptive` 的特点对比、适用场景、成本边界与相对主 Agent 的升降路由说明。
- 明确 `luna_only` 只限制自动 SubAgent 使用 Luna，困难子任务会交还当前主 Agent；`adaptive` 则可根据子目标向下路由或局部向上升级。
- Codex 引导安装在选择路由模式前增加两种策略的简短说明与选择建议。
- `install.sh` 的 Next steps 同步增加两种模式的一行特点说明，降低安装时的选择成本。

## 2.1.2 — 2026-09-07

- 安装/升级指引明确要求：从任意旧版本升级时必须刷新整个 Skill 包，而不是只替换 `SKILL.md` 或个别文件。
- 要求根 Skill、references、scripts、examples、evals、assets、安装脚本与全部随包 Agent profiles 保持同一版本，避免版本混用。
- 明确全量包升级与用户配置迁移的边界：用户 `config.toml`、非托管 `AGENTS.md` 内容和路由配置由引导流程保留/迁移，不随安装包直接删除。
- `install.sh` 增加全量升级提示、已安装版本输出，并明确覆盖刷新当前版本随包 profiles。

## 2.1.1 — 2026-09-07

- 将仓库默认 `README.md` 调整为中文，并在顶部提供英文跳转入口。
- 新增 `README.en.md` 作为完整英文版，并提供返回中文 README 的链接。
- 保留 `README.zh-CN.md` 作为旧链接兼容入口，统一跳转到新的默认中文 README。

## 2.1.0 — 2026-09-07

- 按 OpenAI GPT-6 Astra Model Guidance 与 Eric Provencher《Rethinking skills and prompts for GPT-6 Astra》完成指令审计。
- 将根 `SKILL.md` 从详细 SOP 精简为渐进式披露路由入口；只有实际需要时才加载路由、任务包、生命周期、安装或 Astra 专属文档。
- 将长期 `AGENTS.md` 授权块缩减为稳定授权与路由边界，删除重复的运行时流程。
- 新增 `references/astra-guidance.md`，仅在 Astra Lead / Worker 场景加载，校准持续性、委派、测试、边界与输出。
- RoutePlan 2.0 支持省略固定默认字段；compact task packet 只强制 task_id、请求摘要、子目标和验收条件。
- 澄清只传递给受影响 Worker，不再要求每个 packet 复制全部根澄清。
- 删除 task packet 中重复的 `no_subagents` / `TASK_ACK` / fresh-context 等脚手架字段要求，由生命周期和 Worker profile 统一约束。
- 精简全部 Luna/Terra/Sol/Astra Worker profile 指令，保留叶子边界、验收和简洁结果协议。
- 将小改动验证策略调整为针对性验证，避免 Astra 因重复指令扩大测试范围。
- 单元测试扩展至 39 项，覆盖 compact packet、按需澄清与默认策略省略。

## 2.0.0 — 2026-09-07

- 将项目核心目标正式调整为“在保证可靠完成的前提下最小化预期总模型成本”，主 Agent 保持用户当前模型。
- 路由配置收敛为两种唯一模式：`luna_only` 极致经济与 `adaptive` 自动综合。
- `luna_only` 支持 Luna `low/medium/high/xhigh/max`；Luna 不足时由 Lead 接管，不自动升级昂贵模型。
- `adaptive` 在 Luna、Terra、`gpt-5.6`（Sol 层）与 GPT-6 Astra 中选择最低足够模型与最低足够 reasoning。
- RoutePlan 升级至 schema 2.0，新增成本目标、委派成本理由、模型选择理由、精确绑定状态、上下文预算与结果预算。
- 默认每波最多 3 个 Worker；每个子任务最多 2 个 attempt，禁止机械地从最低价模型一路失败升级。
- 新增 Luna low、Terra medium/high、Sol high/xhigh、Astra high/xhigh/max 精确 profile。
- v1 `additional_responsibilities` 路由表升级时自动备份为 `routing.v1.backup.json`；升级默认推荐 `luna_only`，避免意外增费。
- 删除 v1 自定义四档职责路由逻辑，安装向导收敛为：提问模式、长期委派授权、双模式路由。
- 强化 minimal-sufficient task packet 与 concise-sufficient Worker result，降低重复上下文和汇总 token。
- 新增/更新成本路由、迁移、并发、profile/live-spawn、用户覆盖与上下文预算测试。

## 1.1.1 — 2026-09-02

- 将 `default_mode_request_user_input` 设为 Codex 引导安装的第一个可选问题。
- 用户明确选择开启时，安全合并用户级 `config.toml` 的 `[features]` 设置；拒绝或不修改时保留现有配置。
- 增加 TOML 有效性、重复键、符号链接、幂等写入和既有内容保留测试。
- 明确该开关的实验性和版本依赖，并保留 `request_user_input` 不可用时的普通对话回退。

## 1.1.0 — 2026-09-02

- 将 Codex `$skill-installer` 设为推荐安装入口，并增加安装、升级与配置专用引导模式。
- 引导用户选择全局、当前项目或不安装长期自动委派授权；授权块采用托管标记并保留既有 `AGENTS.md` 内容。
- 可收集 Luna `medium/high/xhigh/max` 四档的额外职责，写入用户级或项目级自定义路由表。
- 自定义路由采用 `raise_only` 合并规则，只能提高内置最低思考强度。
- 在 Default/Plan 模式可用时优先使用 `request_user_input` 解决关键歧义；工具不可用时回退到普通对话。
- RoutePlan 升级到 schema 1.1，记录用户输入状态和已回答的澄清，并阻止待回答计划派遣。
- 新增安全、幂等的引导配置脚本及配套测试。
- 新增 CI 成功后按 `VERSION` 自动创建固定 Git tag 与 GitHub Release 的工作流。

## 1.0.0 — 2026-08-19

- 初始版本。
- 默认 SubAgent 固定为 `gpt-5.6-luna`。
- 提供 `medium/high/xhigh/max` 四个固定 Luna Agent 配置。
- 创建前披露任务、复杂度、模型、思考强度与理由。
- 使用 fresh 线程、自包含任务包与 `TASK_ACK` 防止旧上下文污染。
- 提供路由计划校验脚本、示例、自动测试与安装脚本。