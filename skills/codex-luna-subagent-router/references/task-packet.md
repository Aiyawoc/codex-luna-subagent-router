# Compact Worker 任务包

## 工作包所有权

两档adaptive尽早交出可验收结果，不让Lead先完成全部探索再委派。一个叶子Worker可拥有同一目标的调查、实现、测试及局部修正；planner的work_package/owned_stages只作范围内阶段提示，不扩展权限或强迫无必要阶段。独立复核不与实现合并。见`adaptive-ownership.md`。


目标：给 Worker **足够完成任务的最少上下文**。不要为了形式填空字段或复制 Lead 已读过的大段内容。

## 人类可读

Lead 发给 Worker 的 packet 也是可能被人直接查看的 Agent 间消息，因此：

- 保持正常缩进，不 minify JSON；
- `current_user_request`、`subtask_goal`、`acceptance_criteria` 使用完整、简洁、可读的短语；
- 单词、数字和符号之间使用正常空格，不用去空格、拼接词或难读缩写节省 token；
- 只放会改变 Worker 执行、边界或验收的信息。

## 必需字段

```json
{
  "task_id": "...",
  "current_user_request": "用户当前请求的简短摘要",
  "subtask_goal": "这个 Worker 唯一要完成的目标",
  "acceptance_criteria": [
    "可验证的完成条件"
  ]
}
```

`task_id` 必须与 Worker RoutePlan 一致。`current_user_request` 是简短摘要，不要求逐字复制长提示词。

## 输入预算

将 planner 的 `input_budget` 作为单请求输入预算，交接大任务时在 constraints 中说明可用余量。按需读取文件范围，限制工具返回量，留下路径、关键结论和未解决问题。若已有可靠估算，将整组 `estimated_input_tokens` 放在 RoutePlan 对应 Worker 上。临近预算时交接进度，压缩或分段后再读。详见 [工作规划](work-planning.md)。

## 只在相关时增加

- `root_request_id`：需要额外根任务关联时；若提供必须匹配 RoutePlan。
- `necessary_context`：不属于“已有证据交接”、又无法从仓库/工具廉价恢复且会改变执行的事实。
- `resources`：本任务需要读取、但尚未被作为复用证据交接的文件、symbol、日志或文档位置。
- `evidence_reuse`：已有证据足以减少重复探索时使用；字段与失效规则只在下方 **Evidence reuse** 定义。
- `constraints`：真正影响权限、范围或实现的限制。
- `in_scope` / `out_of_scope`：边界不显然时。
- `clarifications`：只传递**影响当前 Worker** 的已解决澄清，不必复制根任务全部问答。
- `normalized_goal`：原请求特别复杂、需要一个稳定总目标时。
- `output_contract`：只有默认结果协议不够时才覆盖。

不要在 packet 重复 `no_subagents`、fresh context、`TASK_ACK`、结果预算等全局 Worker 规则；这些由 Skill 生命周期和 Agent profile 统一定义。

## 上下文选择

优先给定位信息，让 Worker 自己读取：

- 文件路径 > 文件全文
- symbol / 函数名 > 整个模块
- 日志位置 + 关键错误 > 整份日志
- 已确认决策 > 完整讨论历史

## Evidence reuse

Evidence reuse 与 Worker 线程复用是两件事：**fresh Worker 也可以复用已有证据**。Lead 已经拥有足够、相关且仍有效的证据时，应把最小 Evidence Packet 放入 `evidence_reuse`，避免 Worker 重新做同一轮检索、读取或验证。

```json
{
  "evidence_reuse": {
    "confirmed": ["已经确认、会影响本子任务判断的事实或关系"],
    "sources": ["文件 / symbol / 日志 / 测试 / 运行时证据位置"],
    "covered": ["已经完成且无需重复的探索或验证"],
    "gaps": ["仍未确认、需要 Worker 补齐的证据缺口"],
    "do_not_repeat": ["除非证据失效，否则不要重复的具体探索"]
  }
}
```

只传递本 Worker 会用到的证据；同一事实或位置进入 `evidence_reuse` 后，不再复制到 `necessary_context` / `resources`。`do_not_repeat` 只用于避免冗余探索，不得阻止完成验收所需的新验证。

仅在以下情况重新探索既有覆盖范围：证据不足、已过期、相互冲突、当前 Worker 无法验证其来源，或任务明确要求独立复核。发现这些情况时说明原因并补齐证据，不把旧结论当成不可质疑事实。

## 默认结果协议

Worker 回传面向 Lead，也可能被用户直接打开查看。默认要求：

- 清晰可读，单词和数字之间使用正常空格；
- 只返回会影响 Lead 决策、集成或验收的有效信息；
- 不写过程叙述，不重复 packet，不倾倒原始日志、完整命令输出或大段源码；
- 原始内容只有作为最小必要证据时才保留短摘录；
- 默认目标约 `<= 200` 个英文单词或等量中文；证据确有必要时可以超过，不做硬截断。

```text
TASK_ACK <task_id> — <当前子目标>
STATUS: completed | blocked | failed

RESULT:
<直接结论>

EVIDENCE:
<必要时：文件 / symbol / 行号 / 命令结论等最小证据>

VALIDATION:
<必要时：实际执行且影响结论的验证>

RISK / BLOCKER:
<必要时：仍存在的风险或阻塞>
```

`TASK_ACK`、`STATUS`、`RESULT` 必须存在。`EVIDENCE`、`VALIDATION`、`RISK / BLOCKER` 为空时直接省略，不为格式填充无效内容。
