#!/usr/bin/env python3
"""Validate a cost-aware codex-luna-subagent-router RoutePlan and optionally render its user notice."""

from __future__ import annotations

import delegation_policy

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import sol_policy
import model_catalog
import context_policy
import terra_policy
import outcome_store

SUPPORTED_SCHEMA_VERSIONS = ("2.0", "2.1")
ALLOWED_ROUTING_MODES = delegation_policy.MODES
ALLOWED_LEVELS = ("low", "medium", "high", "xhigh", "max")
ALLOWED_LEAD_LEVELS = ("none",) + ALLOWED_LEVELS + ("ultra", "persistent")
ALLOWED_SURFACES = ("native_subagent", "app_thread")
ALLOWED_USER_INPUT_STATES = ("not_needed", "resolved")
ALLOWED_ROUTE_BINDINGS = ("installed_profile", "live_spawn")
ALLOWED_TASK_KINDS = (
    "leaf",
    "scan",
    "implementation",
    "debug",
    "review",
    "architecture",
    "verification",
    "research",
    "other",
)
ALLOWED_FAILURE_COSTS = ("low", "medium", "high")
CAPABILITY_LEVELS = ("luna", "terra", "sol", "astra")
CAPABILITY_RANK = {name: index for index, name in enumerate(CAPABILITY_LEVELS)}
# Use the same current candidate set as the planner; historical models stay separate.
ADAPTIVE_MODELS = tuple(dict.fromkeys(model for model, _ in outcome_store.PAIRS))
MODEL_CAPABILITY = {
    **{m: spec.tier for m, spec in model_catalog.MODELS.items()},
    "gpt-5.6-terra": "terra",
    "gpt-6.1-sol": "sol",
    "gpt-6-sol": "sol",  # Historical v2.7 Lead identity only.
    "gpt-5.6": "sol",  # Lead/API alias only; not an automatic Worker route.
    "gpt-6.2-astra": "astra",
    "gpt-6-astra": "astra",
}
PROFILE_BY_ROUTE = {
    (model, effort): MODEL_CAPABILITY[model] + "_" + effort
    for model, effort in outcome_store.PAIRS
}
CN_LEVEL = {
    "none": "无",
    "low": "低",
    "medium": "中",
    "high": "高",
    "xhigh": "极高",
    "max": "最高",
}
CN_CAPABILITY = {
    "luna": "Luna",
    "terra": "Terra",
    "sol": "Sol",
    "astra": "Astra",
}
DIRECTION_LABEL = {
    "up": "向上",
    "down": "向下",
    "same": "同层",
}
MODEL_LABEL = {
    "gpt-6-luna": "gpt-6-luna",
    "gpt-6.1-terra": "gpt-6.1-terra (Terra)",
    "gpt-5.6-terra": "gpt-5.6-terra",
    "gpt-6.2-sol": "gpt-6.2-sol (Sol)",
    "gpt-6.1-sol": "gpt-6.1-sol (legacy Sol)",
    "gpt-6-sol": "gpt-6-sol (legacy Sol)",
    "gpt-5.6": "gpt-5.6 (Sol alias)",
    model_catalog.ASTRA: model_catalog.ASTRA,
    "gpt-6.2-astra": "gpt-6.2-astra (legacy Astra)",
    "gpt-6-astra": "gpt-6-astra (legacy Astra)",
}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{5,127}$")


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _require_string(obj: dict[str, Any], key: str, path: str, errors: list[str]) -> str | None:
    value = obj.get(key)
    if not _is_nonempty_string(value):
        errors.append(f"{path}.{key}: must be a non-empty string")
        return None
    return value.strip()


def _require_string_list(obj: dict[str, Any], key: str, path: str, errors: list[str]) -> list[str]:
    value = obj.get(key)
    if not isinstance(value, list):
        errors.append(f"{path}.{key}: must be a list of strings")
        return []
    result: list[str] = []
    for index, item in enumerate(value):
        if not _is_nonempty_string(item):
            errors.append(f"{path}.{key}[{index}]: must be a non-empty string")
        else:
            result.append(item.strip())
    return result


def _normalize_write_path(value: str) -> str:
    path = str(PurePosixPath(value.strip().replace("\\", "/")))
    return path.rstrip("/") or "/"


def _paths_overlap(left: str, right: str) -> bool:
    if left == right:
        return True
    if left == "/" or right == "/":
        return True
    return left.startswith(right + "/") or right.startswith(left + "/")


def _capability_for_model(model: Any) -> str | None:
    return MODEL_CAPABILITY.get(model) if isinstance(model, str) else None


def _route_direction(lead_model: Any, worker_model: Any) -> str | None:
    lead = _capability_for_model(lead_model)
    worker = _capability_for_model(worker_model)
    if lead is None or worker is None:
        return None
    if CAPABILITY_RANK[worker] > CAPABILITY_RANK[lead]:
        return "up"
    if CAPABILITY_RANK[worker] < CAPABILITY_RANK[lead]:
        return "down"
    return "same"


def _validate_clarifications(value: Any, path: str, errors: list[str]) -> list[dict[str, str]]:
    if not isinstance(value, list):
        errors.append(f"{path}: must be a list")
        return []
    result: list[dict[str, str]] = []
    for index, item in enumerate(value):
        item_path = f"{path}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{item_path}: must be an object")
            continue
        question = _require_string(item, "question", item_path, errors)
        answer = _require_string(item, "answer", item_path, errors)
        if question and answer:
            result.append({"question": question, "answer": answer})
    return result


def _validate_dependencies(workers: list[dict[str, Any]], errors: list[str]) -> None:
    ids = {worker.get("task_id") for worker in workers if isinstance(worker.get("task_id"), str)}
    graph: dict[str, list[str]] = {}
    for index, worker in enumerate(workers):
        task_id = worker.get("task_id")
        if not isinstance(task_id, str):
            continue
        deps = worker.get("depends_on", [])
        if not isinstance(deps, list):
            errors.append(f"workers[{index}].depends_on: must be a list")
            continue
        clean: list[str] = []
        for dep_index, dep in enumerate(deps):
            if not isinstance(dep, str) or dep not in ids:
                errors.append(f"workers[{index}].depends_on[{dep_index}]: unknown task_id {dep!r}")
            elif dep == task_id:
                errors.append(f"workers[{index}].depends_on[{dep_index}]: task cannot depend on itself")
            else:
                clean.append(dep)
        graph[task_id] = clean

    state: dict[str, int] = {}

    def visit(node: str, stack: list[str]) -> None:
        marker = state.get(node, 0)
        if marker == 1:
            errors.append(f"workers.depends_on: dependency cycle detected: {' -> '.join(stack + [node])}")
            return
        if marker == 2:
            return
        state[node] = 1
        for dep in graph.get(node, []):
            visit(dep, stack + [node])
        state[node] = 2

    for node in graph:
        visit(node, [])


def validate_plan(data: Any, *, budgets=None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["root: plan must be a JSON object"]

    budgets = budgets or context_policy.limits()
    schema_version = data.get("schema_version")
    if schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        errors.append(f"schema_version: must be one of {', '.join(SUPPORTED_SCHEMA_VERSIONS)}")
    is_v21 = schema_version == "2.1"

    root_request_id = _require_string(data, "root_request_id", "root", errors)
    if root_request_id and not ID_RE.fullmatch(root_request_id):
        errors.append("root.root_request_id: invalid identifier format")

    routing_mode = data.get("routing_mode")
    if routing_mode not in ALLOWED_ROUTING_MODES:
        errors.append(f"root.routing_mode: must be one of {', '.join(ALLOWED_ROUTING_MODES)}")

    lead_model: str | None = None
    if is_v21:
        lead_model = _require_string(data, "lead_model", "root", errors)
        lead_effort = data.get("lead_reasoning_effort")
        if lead_effort in ("ultra", "persistent") and lead_model != model_catalog.ASTRA:
            errors.append("root.lead_reasoning_effort: unsupported extended Lead mode for this model")
        if lead_effort not in ALLOWED_LEAD_LEVELS:
            errors.append(f"root.lead_reasoning_effort: must be one of {', '.join(ALLOWED_LEAD_LEVELS)}")
    elif _is_nonempty_string(data.get("lead_model")):
        lead_model = str(data.get("lead_model")).strip()

    lead_capability = _capability_for_model(lead_model)

    if data.get("cost_objective", "minimize_expected_total_cost") != "minimize_expected_total_cost":
        errors.append('root.cost_objective: when provided, must equal "minimize_expected_total_cost"')
    if data.get("context_budget_policy", "minimal_sufficient") != "minimal_sufficient":
        errors.append('root.context_budget_policy: when provided, must equal "minimal_sufficient"')
    if data.get("result_budget_policy", "concise_sufficient") != "concise_sufficient":
        errors.append('root.result_budget_policy: when provided, must equal "concise_sufficient"')

    if data.get("approval_mode") not in {"notify_and_proceed", "require_user_confirmation"}:
        errors.append("root.approval_mode: must be notify_and_proceed or require_user_confirmation")
    if data.get("on_route_rejected", "lead_only") != "lead_only":
        errors.append('root.on_route_rejected: when provided, must equal "lead_only"; silent model fallback is forbidden')
    if data.get("stale_context_policy", "reject_and_respawn_fresh") != "reject_and_respawn_fresh":
        errors.append('root.stale_context_policy: when provided, must equal "reject_and_respawn_fresh"')

    user_input_state = data.get("user_input_state", "not_needed")
    if user_input_state not in ALLOWED_USER_INPUT_STATES:
        errors.append("root.user_input_state: must be not_needed or resolved; pending user input cannot be dispatched")
    clarifications = _validate_clarifications(data.get("clarifications", []), "root.clarifications", errors)
    if user_input_state == "not_needed" and clarifications:
        errors.append("root.clarifications: must be empty when user_input_state=not_needed")
    if user_input_state == "resolved" and not clarifications:
        errors.append("root.clarifications: must contain at least one answered item when user_input_state=resolved")

    max_attempts = data.get("max_attempts_per_task", 2)
    if not isinstance(max_attempts, int) or isinstance(max_attempts, bool) or not (1 <= max_attempts <= 2):
        errors.append("root.max_attempts_per_task: must be integer 1 or 2")
        max_attempts = 2

    max_concurrent = data.get("max_concurrent_workers", 3)
    if not isinstance(max_concurrent, int) or isinstance(max_concurrent, bool) or not (1 <= max_concurrent <= 3):
        errors.append("root.max_concurrent_workers: must be an integer between 1 and 3")
        max_concurrent = 3

    workers = data.get("workers")
    if not isinstance(workers, list) or not workers:
        errors.append("root.workers: must contain at least one Worker")
        return errors
    if len(workers) > 6:
        errors.append("root.workers: may contain at most 6 Workers across all waves")

    seen_ids: set[str] = set()
    normalized_write_paths: list[tuple[int, int, str, str]] = []
    waves: Counter[int] = Counter()

    for index, raw_worker in enumerate(workers):
        path = f"workers[{index}]"
        if not isinstance(raw_worker, dict):
            errors.append(f"{path}: must be an object")
            continue
        worker = raw_worker

        task_id = _require_string(worker, "task_id", path, errors)
        if task_id:
            if not ID_RE.fullmatch(task_id):
                errors.append(f"{path}.task_id: invalid identifier format")
            if task_id in seen_ids:
                errors.append(f"{path}.task_id: duplicate task_id {task_id}")
            seen_ids.add(task_id)

        attempt = worker.get("attempt", 1)
        if not isinstance(attempt, int) or isinstance(attempt, bool) or not (1 <= attempt <= max_attempts):
            errors.append(f"{path}.attempt: must be an integer between 1 and {max_attempts}")

        wave = worker.get("wave", 1)
        if not isinstance(wave, int) or isinstance(wave, bool) or wave < 1:
            errors.append(f"{path}.wave: must be a positive integer")
            wave = 1
        waves[wave] += 1

        for key in ("brief", "delegation_cost_reason", "selection_reason"):
            _require_string(worker, key, path, errors)

        task_kind = worker.get("task_kind")
        if task_kind not in ALLOWED_TASK_KINDS:
            errors.append(f"{path}.task_kind: must be one of {', '.join(ALLOWED_TASK_KINDS)}")

        complexity = worker.get("complexity")
        effort = worker.get("reasoning_effort")
        failure_cost = worker.get("failure_cost", "medium")
        if complexity not in ALLOWED_LEVELS:
            errors.append(f"{path}.complexity: must be one of {', '.join(ALLOWED_LEVELS)}")
        if effort not in ALLOWED_LEVELS:
            errors.append(f"{path}.reasoning_effort: must be one of {', '.join(ALLOWED_LEVELS)}")
        if failure_cost not in ALLOWED_FAILURE_COSTS:
            errors.append(f"{path}.failure_cost: must be one of {', '.join(ALLOWED_FAILURE_COSTS)}")

        model = worker.get("model")
        if "estimated_input_tokens" in worker:
            try:
                estimate = context_policy.estimate(worker)
                if not isinstance(model, str) or model not in budgets:
                    errors.append(f"{path}.model: no known input budget for this model")
                elif estimate > budgets[model]["input_budget"]:
                    errors.append(f"{path}.estimated_input_tokens: exceeds input budget, narrow or split before dispatch")
            except outcome_store.StoreError as exc:
                errors.append(f"{path}.{exc}")
        override = worker.get("user_model_override", False)
        if not isinstance(override, bool):
            errors.append(f"{path}.user_model_override: must be boolean")
            override = False

        if override:
            if worker.get("override_source") != "user":
                errors.append(f'{path}.override_source: must equal "user" when model override is enabled')
            _require_string(worker, "override_reason", path, errors)
        else:
            if worker.get("override_source") not in {None, ""}:
                errors.append(f"{path}.override_source: must be null without an override")
            if routing_mode == "luna_only" and model != "gpt-6-luna":
                errors.append(f'{path}.model: luna_only mode requires "gpt-6-luna" unless user explicitly overrides')
            if routing_mode in delegation_policy.ADAPTIVE_MODES and model not in ADAPTIVE_MODELS:
                errors.append(f"{path}.model: adaptive mode must use an approved built-in model")

        if not _is_nonempty_string(model):
            errors.append(f"{path}.model: must be a non-empty string")

        minimum_capability: str | None = None
        if is_v21:
            raw_minimum = worker.get("minimum_capability")
            if raw_minimum not in CAPABILITY_LEVELS:
                errors.append(f"{path}.minimum_capability: must be one of {', '.join(CAPABILITY_LEVELS)}")
            else:
                minimum_capability = raw_minimum

            gap_reason = worker.get("capability_gap_reason")
            if gap_reason is not None and not _is_nonempty_string(gap_reason):
                errors.append(f"{path}.capability_gap_reason: when provided, must be a non-empty string")

            worker_capability = _capability_for_model(model)
            if minimum_capability and worker_capability and not override:
                if CAPABILITY_RANK[worker_capability] < CAPABILITY_RANK[minimum_capability]:
                    errors.append(
                        f"{path}.model: capability {worker_capability} is below minimum_capability={minimum_capability}"
                    )

            if minimum_capability and lead_capability:
                if CAPABILITY_RANK[minimum_capability] > CAPABILITY_RANK[lead_capability]:
                    if not _is_nonempty_string(gap_reason):
                        errors.append(
                            f"{path}.capability_gap_reason: required when minimum_capability exceeds Lead capability"
                        )

        if model == terra_policy.TERRA_MODEL:
            if effort != "max":
                errors.append(f"{path}.reasoning_effort: the Terra economic option supports max only")
            if not override and not terra_policy.eligible(worker.get("axes")):
                errors.append(f"{path}.axes: automatic Terra max requires bounded verifiable evidence work")
            axes = worker.get("axes")
            if not override and isinstance(axes, dict) and (
                    axes.get("task_kind") != task_kind or axes.get("failure_cost") != failure_cost):
                errors.append(f"{path}.axes: Terra classification must agree with task_kind and failure_cost")
            if minimum_capability in ("sol", "astra"):
                errors.append(f"{path}.model: Terra max cannot replace a Sol/Astra capability floor")

        if isinstance(model, str) and isinstance(effort, str) and (model, effort) in sol_policy.NEW_PAIRS:
            if worker.get("host_effort_verified") is not True or not _is_nonempty_string(worker.get("host_effort_evidence")):
                errors.append(f"{path}.host_effort_verified: new Sol efforts need current Host model/effort evidence; no silent fallback")
            if effort == "max" and not override:
                errors.append(f"{path}.user_model_override: Sol max requires an explicit user request")
            if effort == "medium" and not override:
                if not sol_policy.medium_eligible(worker.get("axes")) or worker.get("independent_review") is True:
                    errors.append(f"{path}.axes: automatic Sol medium requires bounded verifiable medium-depth design, not independent review")
            if minimum_capability == "astra":
                errors.append(f"{path}.model: Sol effort cannot replace minimum_capability=astra even with an override")

        binding = worker.get("route_binding")
        if binding not in ALLOWED_ROUTE_BINDINGS:
            errors.append(f"{path}.route_binding: must be one of {', '.join(ALLOWED_ROUTE_BINDINGS)}")
        if worker.get("capability_verified") is not True:
            errors.append(f"{path}.capability_verified: must be true before dispatch")

        profile = worker.get("agent_profile")
        if binding == "installed_profile":
            expected = PROFILE_BY_ROUTE.get((model, effort))
            if expected is None:
                errors.append(
                    f"{path}.agent_profile: no installed cost-aware profile exists for model={model} effort={effort}; "
                    "use live_spawn only after capability verification"
                )
            elif profile != expected:
                errors.append(f'{path}.agent_profile: expected "{expected}" for model={model} effort={effort}')
        elif binding == "live_spawn" and profile not in {None, ""}:
            errors.append(f"{path}.agent_profile: live_spawn must use null/omitted profile")

        surface = worker.get("surface")
        if surface not in ALLOWED_SURFACES:
            errors.append(f"{path}.surface: must be one of {', '.join(ALLOWED_SURFACES)}")
        if worker.get("context_mode", "fresh") != "fresh":
            errors.append(f'{path}.context_mode: when provided, must equal "fresh"')
        if worker.get("new_thread", True) is not True:
            errors.append(f"{path}.new_thread: when provided, must be true")
        if worker.get("context_budget", "minimal_sufficient") != "minimal_sufficient":
            errors.append(f'{path}.context_budget: when provided, must equal "minimal_sufficient"')
        if worker.get("result_budget", "concise_sufficient") != "concise_sufficient":
            errors.append(f'{path}.result_budget: when provided, must equal "concise_sufficient"')

        fork_turns = worker.get("fork_turns")
        if surface == "native_subagent" and fork_turns not in {None, "none"}:
            errors.append(f'{path}.fork_turns: native fresh tasks may only use null or "none"')
        if surface == "app_thread" and fork_turns is not None:
            errors.append(f"{path}.fork_turns: app_thread must use null/omitted; create a new thread instead")

        write_paths = worker.get("write_paths", [])
        if not isinstance(write_paths, list):
            errors.append(f"{path}.write_paths: must be a list")
        else:
            for path_index, write_path in enumerate(write_paths):
                if not _is_nonempty_string(write_path):
                    errors.append(f"{path}.write_paths[{path_index}]: must be a non-empty string")
                    continue
                normalized_write_paths.append((index, wave, task_id or path, _normalize_write_path(write_path)))

        packet = worker.get("task_packet")
        packet_path = f"{path}.task_packet"
        if not isinstance(packet, dict):
            errors.append(f"{packet_path}: must be an object")
            continue

        packet_root_id = packet.get("root_request_id")
        if packet_root_id is not None:
            if not _is_nonempty_string(packet_root_id):
                errors.append(f"{packet_path}.root_request_id: when provided, must be a non-empty string")
                packet_root_id = None
            elif root_request_id and packet_root_id.strip() != root_request_id:
                errors.append(f"{packet_path}.root_request_id: must match root.root_request_id")

        packet_task_id = _require_string(packet, "task_id", packet_path, errors)
        if task_id and packet_task_id and packet_task_id != task_id:
            errors.append(f"{packet_path}.task_id: must match Worker task_id")

        for key in ("current_user_request", "subtask_goal"):
            _require_string(packet, key, packet_path, errors)
        for key in ("normalized_goal", "output_contract"):
            if key in packet:
                _require_string(packet, key, packet_path, errors)

        packet_clarifications = _validate_clarifications(
            packet.get("clarifications", []), f"{packet_path}.clarifications", errors
        )
        for clarification in packet_clarifications:
            if clarification not in clarifications:
                errors.append(
                    f"{packet_path}.clarifications: may include only resolved root clarifications relevant to this Worker"
                )

        for key in ("in_scope", "out_of_scope", "necessary_context", "resources", "constraints"):
            if key in packet:
                _require_string_list(packet, key, packet_path, errors)
        acceptance = _require_string_list(packet, "acceptance_criteria", packet_path, errors)
        if not acceptance:
            errors.append(f"{packet_path}.acceptance_criteria: must contain at least one completion criterion")

        for flag in ("no_subagents", "sole_source_of_truth", "start_response_with_task_ack"):
            if flag in packet and packet.get(flag) is not True:
                errors.append(f"{packet_path}.{flag}: when provided, must be true")

    for wave, count in waves.items():
        if count > max_concurrent:
            errors.append(f"workers.wave: wave {wave} has {count} workers, above max_concurrent_workers={max_concurrent}")

    _validate_dependencies([w for w in workers if isinstance(w, dict)], errors)

    for left_index in range(len(normalized_write_paths)):
        wi, wave_i, id_i, path_i = normalized_write_paths[left_index]
        for right_index in range(left_index + 1, len(normalized_write_paths)):
            wj, wave_j, id_j, path_j = normalized_write_paths[right_index]
            if wi == wj or wave_i != wave_j:
                continue
            if _paths_overlap(path_i, path_j):
                errors.append(
                    f"workers.write_paths: same-wave overlap between {id_i} ({path_i}) and {id_j} ({path_j})"
                )

    return errors


def render_notice(data: dict[str, Any]) -> str:
    workers = data.get("workers", [])
    approval_mode = data.get("approval_mode")
    suffix = "等待用户确认后执行。" if approval_mode == "require_user_confirmation" else "通知后直接执行。"
    state = data.get("user_input_state", "not_needed")
    clarification_count = len(data.get("clarifications", []))
    clarification_summary = f"已合并 {clarification_count} 项用户澄清" if state == "resolved" else "无需额外用户澄清"
    lead_model = data.get("lead_model")
    lead_effort = data.get("lead_reasoning_effort")
    lines = [
        f"准备创建 {len(workers)} 个 SubAgent；{suffix}",
        f"路由模式：{data.get('routing_mode', '<missing>')}",
        "成本目标：最小化预期总成本",
    ]
    if lead_model:
        lines.append(
            f"主 Agent：{MODEL_LABEL.get(lead_model, lead_model)} / {CN_LEVEL.get(lead_effort, lead_effort)} ({lead_effort})"
        )
    lines.extend([f"用户输入：{clarification_summary}", ""])

    for index, worker in enumerate(workers, start=1):
        effort = worker.get("reasoning_effort", "unknown")
        complexity = worker.get("complexity", "unknown")
        model = worker.get("model", "<missing>")
        minimum = worker.get("minimum_capability")
        direction = _route_direction(lead_model, model)
        lines.extend(
            [
                f"{index}. {worker.get('brief', '<missing brief>')}",
                f"   - task_id：{worker.get('task_id', '<missing>')}",
                f"   - 类型：{worker.get('task_kind', '<missing>')}",
                f"   - 复杂度：{CN_LEVEL.get(complexity, complexity)} ({complexity})",
                f"   - 模型：{MODEL_LABEL.get(model, model)}",
                f"   - 思考强度：{CN_LEVEL.get(effort, effort)} ({effort})",
                f"   - Agent：{worker.get('agent_profile') or worker.get('route_binding', '<missing>')}",
            ]
        )
        if minimum:
            lines.append(f"   - 最低能力：{CN_CAPABILITY.get(minimum, minimum)} ({minimum})")
        if direction:
            lines.append(f"   - 路由方向：{DIRECTION_LABEL[direction]} ({direction})")
        if worker.get("capability_gap_reason"):
            lines.append(f"   - 能力差距理由：{worker['capability_gap_reason']}")
        lines.extend(
            [
                "   - 上下文：fresh / minimal_sufficient",
                f"   - 委派成本理由：{worker.get('delegation_cost_reason', '<missing>')}",
                f"   - 选择理由：{worker.get('selection_reason', '<missing>')}",
                "",
            ]
        )
    return "\n".join(lines).rstrip()


def _load(path: str) -> Any:
    if path == "-":
        return json.load(sys.stdin)
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="RoutePlan JSON path, or - for stdin")
    parser.add_argument("--notice", action="store_true", help="Print the exact pre-dispatch user notice")
    context_policy.add_arguments(parser)
    parser.add_argument("--project-root", type=Path, help="Project used for Codex and Router context settings")
    args = parser.parse_args(argv)

    try:
        data = _load(args.plan)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read plan: {exc}", file=sys.stderr)
        return 2

    budgets = None
    if (isinstance(data, dict) and isinstance(data.get("workers"), list)
            and any(isinstance(w, dict) and "estimated_input_tokens" in w for w in data["workers"])):
        try:
            root = args.project_root or Path.cwd()
            budgets = context_policy.resolve(args, outcome_store.effective_config(root), root)
        except (ValueError, OSError) as exc:
            print(f"ERROR: invalid context settings: {exc}", file=sys.stderr)
            return 2
    errors = validate_plan(data, budgets=budgets)
    if errors:
        print(f"INVALID: {len(errors)} error(s)", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"OK: valid RoutePlan with {len(data['workers'])} Worker(s)")
    if args.notice:
        print()
        print(render_notice(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
