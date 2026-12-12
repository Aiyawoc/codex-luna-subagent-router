"""Sanitized planner observations for v2.7 execution-shape/runtime-health reporting."""
from __future__ import annotations

import delegation_policy

from collections import Counter
from pathlib import Path
import hashlib
import re
import uuid

import outcome_store as store
import runtime_support

VERSION = "1.0"
LEGACY_POLICY_VERSIONS = frozenset({"2026-11-02.ownership-v1", delegation_policy.VERSION})
SHAPES = ("local_serial", "local_parallel_tools", "subagent")
ACTIONS = ("probe_first_real_worker", "use_ready_wave", "hold_new_spawns")


def worker_key(scope_id, worker_id):
    """Stable, non-reversible local linkage; never store worker labels or paths."""
    if not isinstance(worker_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{5,127}", worker_id):
        raise store.StoreError("invalid worker id")
    return hashlib.sha256((scope_id + "\0" + worker_id).encode()).hexdigest()


def default_path(registry=None):
    base = Path(registry or store.default_registry_path())
    return base.with_name("planning.jsonl")


def project_path(project_root):
    root = Path(project_root).expanduser().resolve()
    return root / ".codex/codex-luna-subagent-router/state/planning.jsonl"


def from_plan(plan, scope_id):
    shapes = Counter(d.get("execution_shape") for d in plan.get("decisions", []))
    if any(key not in SHAPES for key in shapes):
        raise store.StoreError("plan contains an unknown execution shape")
    action = plan.get("runtime_health_action")
    if action not in ACTIONS:
        raise store.StoreError("plan contains an unknown runtime health action")
    row = {
        "schema_version": VERSION,
        "plan_id": plan.get("plan_id") or uuid.uuid4().hex,
        "scope_id": scope_id,
        "router_version": runtime_support.skill_version(),
        "routing_mode": plan.get("routing_mode"),
        "lead_model": plan.get("lead_model"),
        "lead_effort": plan.get("lead_effort"),
        "task_count": len(plan.get("decisions", [])),
        "execution_shapes": {key: int(shapes.get(key, 0)) for key in SHAPES},
        "planned_workers": len(plan.get("workers", [])),
        "ready_workers": len(plan.get("ready_worker_ids", [])),
        "open_workers": plan.get("open_workers"),
        "effective_wave_limit": plan.get("effective_wave_limit"),
        "runtime_health": plan.get("runtime_health"),
        "effective_runtime_health": plan.get("effective_runtime_health"),
        "runtime_health_action": action,
        "health_probe": plan.get("health_probe_worker_id") is not None,
        "recorded_at": store.timestamp(),
    }
    policy = plan.get("delegation_policy")
    if policy is not None:
        if policy != delegation_policy.describe(plan.get("routing_mode")):
            raise store.StoreError("invalid delegation policy metadata")
        row["delegation_policy_version"] = policy["version"]
        row["ownership_promotions"] = sum(
            d.get("delegation_trigger") in delegation_policy.OWNERSHIP_TRIGGERS
            for d in plan.get("decisions", []))
        # Source of truth for new, non-token delegation metrics. A planned or
        # ready worker is NOT considered spawned until a linked receipt exists.
        ready = set(plan.get("ready_worker_ids", []))
        row["handoff_candidates"] = sum(d.get("handoff_candidate") is True for d in plan.get("decisions", []))
        row["delegated_work_packages"] = sum(d.get("decision") == "delegate" for d in plan.get("decisions", []))
        row["planned_worker_routes"] = [
            {"worker_key": worker_key(scope_id, worker["worker_id"]),
             "model": worker["model"], "effort": worker["effort"],
             "ready": worker["worker_id"] in ready}
            for worker in plan.get("workers", [])
        ]
    return row


def validate(row, *, historical=False):
    required = {
        "schema_version", "plan_id", "scope_id", "router_version", "routing_mode",
        "lead_model", "lead_effort", "task_count", "execution_shapes",
        "planned_workers", "ready_workers", "open_workers", "effective_wave_limit",
        "runtime_health", "effective_runtime_health", "runtime_health_action",
        "health_probe", "recorded_at",
    }
    optional = {"delegation_policy_version", "ownership_promotions", "handoff_candidates",
                "delegated_work_packages", "planned_worker_routes"}
    if (not isinstance(row, dict) or not required.issubset(row)
            or set(row) - required - optional or row.get("schema_version") != VERSION):
        raise store.StoreError("invalid planning observation schema")
    old_optional = {"delegation_policy_version", "ownership_promotions"}
    new_optional = optional - old_optional
    if set(row) & old_optional:
        if (not old_optional.issubset(row) or row.get("delegation_policy_version") not in LEGACY_POLICY_VERSIONS
                or type(row.get("ownership_promotions")) is not int
                or type(row.get("task_count")) is not int
                or not 0 <= row["ownership_promotions"] <= row["task_count"]):
            raise store.StoreError("invalid ownership policy observation")
    if set(row) & new_optional:
        if not new_optional.issubset(row) or not old_optional.issubset(row):
            raise store.StoreError("incomplete delegation observation")
        for field in ("handoff_candidates", "delegated_work_packages"):
            if type(row[field]) is not int or not 0 <= row[field] <= row["task_count"]:
                raise store.StoreError("invalid delegation opportunity count")
        if row["delegated_work_packages"] > row["handoff_candidates"]:
            raise store.StoreError("delegations cannot exceed available handoff candidates")
        routes = row["planned_worker_routes"]
        if not isinstance(routes, list) or len(routes) != row["planned_workers"]:
            raise store.StoreError("invalid planned worker routes")
        keys = set()
        for route in routes:
            if (not isinstance(route, dict) or set(route) != {"worker_key", "model", "effort", "ready"}
                    or not isinstance(route["worker_key"], str)
                    or not re.fullmatch(r"[0-9a-f]{64}", route["worker_key"])
                    or (route["model"], route["effort"]) not in (store.KNOWN_PAIRS if historical else store.PAIRS)
                    or type(route["ready"]) is not bool or route["worker_key"] in keys):
                raise store.StoreError("invalid worker linkage metadata")
            keys.add(route["worker_key"])
        if sum(route["ready"] for route in routes) != row["ready_workers"]:
            raise store.StoreError("ready worker linkage does not match recorded count")
    if not isinstance(row["plan_id"], str) or len(row["plan_id"]) != 32:
        raise store.StoreError("invalid plan id")
    if not isinstance(row["scope_id"], str) or not (row["scope_id"] == "global" or row["scope_id"].startswith("project-")):
        raise store.StoreError("invalid planning scope")
    if row["routing_mode"] not in delegation_policy.MODES:
        raise store.StoreError("invalid planning routing mode")
    if row["runtime_health"] not in ("unknown", "healthy", "degraded") or row["effective_runtime_health"] not in ("unknown", "healthy", "degraded"):
        raise store.StoreError("invalid runtime health")
    if row["runtime_health_action"] not in ACTIONS or type(row["health_probe"]) is not bool:
        raise store.StoreError("invalid runtime health observation")
    if not isinstance(row["execution_shapes"], dict) or set(row["execution_shapes"]) != set(SHAPES):
        raise store.StoreError("invalid execution shape counts")
    for key in ("task_count", "planned_workers", "ready_workers", "open_workers", "effective_wave_limit"):
        if type(row[key]) is not int or row[key] < 0:
            raise store.StoreError("invalid planning count")
    if sum(row["execution_shapes"].values()) != row["task_count"] or any(type(v) is not int or v < 0 for v in row["execution_shapes"].values()):
        raise store.StoreError("execution shape counts do not match task count")
    store.parse_time(row["recorded_at"])
    return row


def append(path, row):
    validate(row)
    with store.locked(path):
        store.write_line(path, row)
    return row


def read(path=None):
    rows, invalid = store.load_lines(Path(path or default_path()))
    valid = []
    for row in rows:
        try:
            valid.append(validate(row, historical=True))
        except (ValueError, TypeError, KeyError):
            invalid += 1
    return valid, invalid


def _statistics_rows(rows, invalid, scope=None):
    rows = [r for r in rows if scope is None or r["scope_id"] == scope]
    shapes = Counter()
    actions = Counter()
    for row in rows:
        shapes.update(row["execution_shapes"])
        actions[row["runtime_health_action"]] += 1
    return {
        "plans": len(rows),
        "execution_shapes": {key: int(shapes.get(key, 0)) for key in SHAPES},
        "planned_workers": sum(r["planned_workers"] for r in rows),
        "ready_workers": sum(r["ready_workers"] for r in rows),
        "health_probes": sum(1 for r in rows if r["health_probe"]),
        "runtime_health_actions": dict(actions),
        "routing_modes": dict(Counter(row["routing_mode"] for row in rows)),
        "policy_version_counts": dict(Counter(row.get("delegation_policy_version", "legacy") for row in rows)),
        "ownership_promotions": sum(row.get("ownership_promotions", 0) for row in rows),
        "handoff_candidates": sum(row.get("handoff_candidates", 0) for row in rows),
        "delegated_work_packages": sum(row.get("delegated_work_packages", 0) for row in rows),
        "plans_with_linkage": sum("planned_worker_routes" in row for row in rows),
        "target_usage_shares": dict(delegation_policy.TARGET_SHARES),
        "observed_usage_share": None,
        "share_interpretation": "30%/50% are evaluation goals, not measured usage, Worker counts or enforced quotas.",
        "invalid_planning_rows": invalid,
        "latest_recorded_at": max((r["recorded_at"] for r in rows), default=None),
    }


def statistics(path=None, scope=None):
    rows, invalid = read(path)
    return _statistics_rows(rows, invalid, scope)


def statistics_many(paths, scope=None):
    combined, invalid = [], 0
    seen = set()
    for path in paths:
        rows, bad = read(path)
        invalid += bad
        for row in rows:
            if row["plan_id"] in seen:
                continue
            seen.add(row["plan_id"])
            combined.append(row)
    return _statistics_rows(combined, invalid, scope)
