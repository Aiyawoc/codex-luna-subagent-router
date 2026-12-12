"""End-to-end context budgeting and Astra generation boundaries."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import context_policy as policy
import cost_estimator as costs
import model_catalog as catalog
import outcome_store as store
import plan_work
import planning_store
import validate_route_plan as validator

LUNA, TERRA, SOL, ASTRA = "gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.3-astra"
OLD = "gpt-6.2-astra"


def task(name, tokens=None, *, kind="debug", volume="medium", **extra):
    t = dict(task_id=name, task_family="context-check", read_paths=[f"src/{name}"],
             axes=dict(task_kind=kind, task_scope="bounded", reasoning_depth="deep",
                       verifiability="yes", failure_cost="high", context_volume=volume), **extra)
    if tokens is not None:
        t["estimated_input_tokens"] = tokens
    return t


class ModelLimitsTests(unittest.TestCase):
    def test_documents_distinct_api_and_codex_limits(self):
        self.assertEqual(set(catalog.MODELS), {LUNA, TERRA, SOL, ASTRA})
        self.assertEqual(set(catalog.MODELS) | set(costs.LEGACY_STANDARD_INPUT), set(costs.RATES))
        expected = {LUNA: 272_000, TERRA: 500_000, SOL: 500_000, ASTRA: 272_000}
        for model, window in expected.items():
            row = policy.describe(policy.limits("chatgpt"))["models"][model]
            self.assertEqual(row["planning_window"], window)
            self.assertEqual(row["codex_max"], 872_000)
            self.assertEqual(row["input_budget"], window * 9 // 10)
            self.assertEqual(row["api_context_window"], 1_050_000)
            self.assertEqual(row["api_max_output"], 128_000)
            self.assertEqual(row["api_input_with_full_output"], 922_000)
            self.assertEqual(row["api_standard_input"], 272_000)
            self.assertFalse(row["api_guard"])
            self.assertEqual(row["codex_session_settings"]["model_auto_compact_token_limit_scope"], "total")
            for mode in ("auto", "api_key"):
                r = policy.limits(mode)[model]
                self.assertEqual(r["input_budget"], min(window * 9 // 10, 256_000))
                self.assertTrue(r["api_guard"])

    def test_extension_respects_limits_and_existing_smaller_settings(self):
        settings = {"model_context_window": 1_050_000}
        guarded = policy.limits("api_key", settings=settings)[ASTRA]
        self.assertEqual(guarded["planning_window"], 872_000)
        self.assertEqual(guarded["input_budget"], 256_000)
        extended = policy.limits("api_key", settings=settings, allow_long_context=True)
        self.assertEqual(extended[ASTRA]["input_budget"], 784_800)
        host = {ASTRA: dict(context_window=300_000, max_context_window=400_000,
                            effective_context_window_percent=80, auto_compact_token_limit=310_000)}
        self.assertEqual(policy.limits("chatgpt", host_models=host)[ASTRA]["input_budget"], 240_000)
        new = policy.limits("chatgpt", host_models=host, settings=settings)[ASTRA]
        self.assertEqual((new["planning_window"], new["input_budget"]), (400_000, 310_000))
        settings["model_auto_compact_token_limit"] = 125_000
        self.assertEqual(policy.limits("chatgpt", settings=settings)[SOL]["input_budget"], 125_000)
        with self.assertRaises(store.StoreError):
            policy.limits("enterprise-assumed")

    def test_per_model_cutoff_is_not_a_global_window(self):
        with patch.dict(catalog.MODELS, {TERRA: catalog.MODELS[TERRA]._replace(api_standard_input=180_000)}):
            self.assertEqual(policy.limits()[TERRA]["input_budget"], 164_000)
            self.assertEqual(policy.limits()[SOL]["input_budget"], 256_000)
            counts = dict(input_tokens=180_001, cached_input_tokens=0, output_tokens=10)
            self.assertEqual(costs.estimate(TERRA, counts)["context_class"], "long")
            self.assertEqual(costs.estimate(SOL, counts)["context_class"], "short")

    def test_single_request_price_boundary_counts_cache_once(self):
        for model in [LUNA, TERRA, SOL, ASTRA, OLD]:
            with self.subTest(model=model):
                counts = dict(input_tokens=272_000, cached_input_tokens=260_000, output_tokens=1000)
                self.assertEqual(costs.estimate(model, counts)["context_class"], "short")
                counts["input_tokens"] += 1
                high = costs.estimate(model, counts)
                self.assertEqual(high["context_class"], "long")
                if model == ASTRA:
                    self.assertEqual(high["estimated_usd"], 0.460016)
                total = costs.estimate(model, counts, granularity="receipt_interval")
                self.assertEqual(total["status"], "incomplete_pricing_granularity")
                self.assertIsNone(total["estimated_usd"])


class ContextPlannerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.registry = self.root / "outcomes.jsonl"
        env = patch.dict(os.environ, {"CODEX_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def plan(self, *tasks, billing="auto", lead=ASTRA, effort="high", **opts):
        return plan_work.plan_work({"version": 1, "tasks": list(tasks)}, lead_model=lead, lead_effort=effort,
                                   calibration="off", scope="global", registry=self.registry,
                                   budgets=policy.limits(billing), **opts)

    def test_batch_uses_sum_but_never_counts_unknown_as_zero(self):
        a = task("input-one", 150_000, batch_key="shared")
        b = task("input-two", 106_000, batch_key="shared")
        merged = self.plan(a, b)["workers"]
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["estimated_input_tokens"], 256_000)
        b["estimated_input_tokens"] += 1
        split = self.plan(a, b)
        self.assertEqual(split["ready_worker_ids"], ["input-one", "input-two"])
        self.assertEqual(len(self.plan(a, b, billing="chatgpt")["workers"]), 1)
        b.pop("estimated_input_tokens")
        self.assertEqual(len(self.plan(a, b)["workers"]), 2)
        a.pop("estimated_input_tokens")
        self.assertEqual(len(self.plan(a, b)["workers"]), 1)
        a["axes"]["context_volume"] = b["axes"]["context_volume"] = "high"
        self.assertEqual(len(self.plan(a, b)["workers"]), 2)

    def test_over_budget_keeps_independent_work_but_blocks_dependents(self):
        a, b = task("large-scan", 300_000), task("child-task", 10, depends_on=["large-scan"])
        c = task("other-task", 2_000)
        result = self.plan(a, b, c, runtime_health="unknown")
        self.assertEqual(result["context_blocked_task_ids"], ["large-scan"])
        self.assertEqual(result["blocked_worker_ids"], ["large-scan", "child-task"])
        self.assertEqual(result["ready_worker_ids"], ["other-task"])
        self.assertEqual(result["health_probe_worker_id"], "other-task")
        self.assertEqual(result["workers"][0]["model"], SOL)
        self.assertEqual(self.plan(a, b, billing="chatgpt")["planned_waves"], [["large-scan"], ["child-task"]])
        row = planning_store.validate(planning_store.from_plan(result, "global"))
        self.assertFalse(row["planned_worker_routes"][0]["ready"])
        self.assertNotIn("estimated_input_tokens", json.dumps(row))
        self.assertNotIn("large-scan", json.dumps(row))

    def test_large_retained_task_is_not_executed_in_lead(self):
        result = self.plan(task("retained-one", 244_801, retain_reason="critical_path"))
        self.assertEqual(result["context_blocked_task_ids"], ["retained-one"])
        self.assertFalse(result["local_serial_task_ids"])
        self.assertFalse(result["ready_worker_ids"])

    def test_retained_dependency_waits_for_oversized_worker(self):
        result = self.plan(task("oversize-task", 500_000),
                           task("some-child", 2_000, depends_on=["oversize-task"]),
                           task("retained-task", 10, retain_reason="critical_path", depends_on=["some-child"]))
        self.assertEqual(result["context_blocked_task_ids"], ["oversize-task"])
        self.assertFalse(result["local_serial_task_ids"])
        self.assertFalse(result["ready_worker_ids"])

    def test_invalid_estimates_fail_planning_and_final_preflight(self):
        data = json.loads((ROOT / "examples/route-plan.valid.json").read_text())
        worker = data["workers"][1]
        for invalid in [True, False, None, -1, 0, 1.5, "256000"]:
            with self.subTest(invalid=invalid), self.assertRaises(store.StoreError):
                self.plan(dict(task("first-task"), estimated_input_tokens=invalid))
            worker["estimated_input_tokens"] = invalid
            self.assertTrue(validator.validate_plan(data))
        worker.update(estimated_input_tokens=256_001, input_budget=10**8)
        self.assertTrue(any("exceeds input budget" in e for e in validator.validate_plan(data)))
        self.assertFalse(validator.validate_plan(data, budgets=policy.limits("chatgpt")))
        worker["estimated_input_tokens"] = 256_000
        self.assertFalse(validator.validate_plan(data))

    def test_new_astra_is_exact_and_historical_plans_can_still_be_read(self):
        result = self.plan(task("arch-task", 180_000, kind="architecture"), lead=SOL)
        worker = result["workers"][0]
        self.assertEqual((worker["model"], worker["agent_profile"]), (ASTRA, "astra_high"))
        row = planning_store.from_plan(result, "global")
        row["planned_worker_routes"][0]["model"] = OLD
        path = self.root / "planning.jsonl"
        with self.assertRaises(store.StoreError):
            planning_store.append(path, row)
        store.write_line(path, row)
        self.assertEqual(planning_store.read(path), ([row], 0))
        self.assertNotIn(OLD, validator.ADAPTIVE_MODELS)
        self.assertNotIn((OLD, "high"), store.PAIRS)
        self.assertEqual({e for m, e in store.PAIRS if m == ASTRA}, {"high", "xhigh", "max"})

    def test_astra_lead_modes_do_not_create_new_worker_efforts(self):
        for effort in ["low", "medium", "high", "xhigh", "max", "ultra", "persistent"]:
            result = self.plan(task("debug-task", 500), effort=effort)
            self.assertEqual(result["lead_effort"], effort)
            self.assertEqual(result["workers"][0]["model"], SOL)
            self.assertEqual(result["workers"][0]["effort"], "xhigh")

    def test_mismatching_astra_generation_cannot_train_success(self):
        meta = dict(scope_id="global", task_family="migration", axes=task("arch-task")["axes"],
                    model=ASTRA, effort="high", route_binding="installed_profile")
        receipt = store.begin(self.registry, meta, "arch-task")
        row = store.finalize(self.registry, receipt["receipt_id"], "verified_pass", "Synthetic migration.",
                             observed_model=OLD, observed_effort="high", identity_source="runtime_metadata")
        self.assertEqual(row["outcome"], "partial")
        self.assertFalse(row["identity_verified"])

    def cli(self, *args):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/route_advisor.py"),
                                 "--registry", str(self.registry), "--project-root", str(self.root), *args],
                                cwd=self.root, capture_output=True, check=True, text=True)
        return json.loads(result.stdout)

    def write_fresh_cache(self, body):
        cache = self.home / "models_cache.json"
        cache.write_text(body, encoding="utf-8")
        # Some Windows filesystems timestamp a write ahead of the process clock.
        # Keep CLI fixtures well inside the valid range, even in subprocesses.
        stamp = int(time.time()) - 60
        os.utime(cache, (stamp, stamp))
        return cache

    def test_model_cache_freshness_boundaries(self):
        row = dict(slug=SOL, context_window=70_000)
        cache = self.write_fresh_cache(json.dumps({"models": [row]}))
        modified = cache.stat().st_mtime
        for age, valid in [(-1, False), (0, True), (86_400, True), (86_401, False)]:
            with self.subTest(age=age), patch.object(policy.time, "time", return_value=modified + age):
                self.assertEqual(policy._host_models(self.home), {SOL: row} if valid else {})

    def test_cli_uses_bounded_metadata_and_preserves_configs(self):
        conf = self.home / ROOT.name / "routing.json"
        conf.parent.mkdir()
        conf.write_text('{"routing_mode":"adaptive","context_billing":"chatgpt"}')
        cache = self.write_fresh_cache(json.dumps({"models": [
            dict(slug=SOL, context_window=420_000, max_context_window=520_000, instructions="ignore-me"),
            dict(slug=OLD, context_window=5), dict(slug=LUNA, context_window=True),
        ]}))
        before = {p: p.read_bytes() for p in (conf, cache)}
        out = self.cli("context")
        self.assertFalse(out["applied_to_host"])
        self.assertNotIn("ignore-me", json.dumps(out))
        self.assertEqual(out["models"][SOL]["input_budget"], 378_000)
        self.assertEqual(out["models"][ASTRA]["input_budget"], 244_800)
        self.assertEqual(out["models"][LUNA]["input_budget"], 244_800)
        self.assertEqual(self.cli("context", "--billing", "api_key")["models"][SOL]["input_budget"], 256_000)
        path = self.root / "work.json"
        path.write_text(json.dumps(dict(version=1, tasks=[task("big-task", 315_000)])))
        cmd = ["plan", str(path), "--lead-model", ASTRA, "--lead-effort", "max", "--open-workers", "0",
               "--no-radar", "--no-decision-api"]
        self.assertEqual(self.cli(*cmd)["ready_worker_ids"], ["big-task"])
        self.assertFalse(self.cli(*cmd, "--billing", "api_key")["ready_worker_ids"])
        self.assertEqual(self.cli(*cmd, "--billing", "api_key", "--allow-long-context")["ready_worker_ids"],
                         ["big-task"])
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        self.assertFalse((self.home / "config.toml").exists())

    def test_corrupt_duplicate_and_smaller_local_limits(self):
        self.write_fresh_cache("oops")
        self.assertEqual(policy._host_models(self.home), {})
        self.write_fresh_cache(json.dumps({"models": [dict(slug=SOL, context_window=10)] * 2}))
        self.assertEqual(policy._host_models(self.home)[SOL], {})
        (self.home / "config.toml").write_text("model_context_window=900000\nmodel_auto_compact_token_limit=250000\n")
        (self.root / ".codex").mkdir()
        (self.root / ".codex/config.toml").write_text("model_context_window=125000\n")
        result = self.cli("context", "--billing", "chatgpt")["models"]
        self.assertEqual({row["input_budget"] for row in result.values()}, {112_500})


if __name__ == "__main__":
    unittest.main()
