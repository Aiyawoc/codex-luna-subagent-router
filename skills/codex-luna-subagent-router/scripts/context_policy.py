"""Per-model Codex planning budgets. This module never reads credentials or writes config."""
from __future__ import annotations

import json
import time
import tomllib
from pathlib import Path

import model_catalog
import outcome_store as store

BILLING = ("auto", "api_key", "chatgpt")
INPUT_RESERVE = 16_000     # headroom for the next tool result and estimation error
CACHE_LIMIT = 4 * 1024 * 1024


def _positive(value):
    return type(value) is int and value > 0


def _host_models(home):
    """Use only fresh exact-slug hints. The catalog does not prove access or execution."""
    try:
        path = store.safe_path(home / "models_cache.json")
        if not 0 <= time.time() - path.stat().st_mtime <= 86400:
            return {}
        with path.open("rb") as handle:
            raw = handle.read(CACHE_LIMIT + 1)
        if len(raw) > CACHE_LIMIT:
            return {}
        data = json.loads(raw)
        if not isinstance(data, dict) or not isinstance(data.get("models"), list):
            return {}
        rows = {}
        for row in data["models"]:
            slug = row.get("slug") if isinstance(row, dict) else None
            if isinstance(slug, str) and slug in model_catalog.MODELS:
                rows[slug] = {} if slug in rows else row
        return rows
    except (ValueError, OSError, RecursionError):
        return {}


def _settings(home, root):
    """Take the more restrictive visible user/project values, not arbitrary profiles."""
    settings = {}
    files = [home / "config.toml"]
    if root is not None:
        files.append(Path(root) / ".codex/config.toml")
    for path in files:
        try:
            with store.safe_path(path).open("rb") as handle:
                raw = handle.read(512 * 1024 + 1)
            if len(raw) > 512 * 1024:
                continue
            data = tomllib.loads(raw.decode("utf-8"))
        except (ValueError, OSError, RecursionError):
            continue
        for key in ("model_context_window", "model_auto_compact_token_limit"):
            value = data.get(key)
            if _positive(value):
                settings[key] = min(settings.get(key, value), value)
    return settings


def limits(billing="auto", *, allow_long_context=False, host_models=None, settings=None):
    """Calculate the active planning window independently from single-request API pricing."""
    if billing not in BILLING or type(allow_long_context) is not bool:
        raise store.StoreError("invalid context billing options")
    settings = settings or {}
    result = {}
    for name, spec in model_catalog.MODELS.items():
        host = (host_models or {}).get(name, {})
        window = host.get("context_window")
        source = "host_catalog"
        if not _positive(window):
            window = spec.codex_default
            source = "codex_default"
        maximum = spec.codex_max
        if _positive(host.get("max_context_window")):
            maximum = min(maximum, host["max_context_window"])
        configured = settings.get("model_context_window")
        if _positive(configured):
            window = configured
            source = "bounded_config"
        window = min(window, maximum)
        percent = host.get("effective_context_window_percent")
        percent = min(percent, 90) if _positive(percent) else 90
        soft = max(1, window * percent // 100)
        for compact in (host.get("auto_compact_token_limit"), settings.get("model_auto_compact_token_limit")):
            if _positive(compact):
                soft = min(soft, compact)
        protect = billing != "chatgpt" and not allow_long_context
        if protect:
            soft = min(soft, max(1, spec.api_standard_input - INPUT_RESERVE))
        result[name] = dict(
            billing=billing, window_source=source, planning_window=window,
            input_budget=soft, api_guard=protect,
            api_standard_input=spec.api_standard_input,
        )
    return result


def resolve(args, config, root):
    home = store.codex_home()
    return limits(args.billing or config.get("context_billing", "auto"),
                  allow_long_context=args.allow_long_context,
                  host_models=_host_models(home), settings=_settings(home, root))


def add_arguments(parser):
    parser.add_argument("--billing", choices=BILLING,
                        help="Codex billing source. auto protects the API standard threshold when unknown.")
    parser.add_argument("--allow-long-context", action="store_true",
                        help="Allow above-standard API inputs for this invocation, within the Host budget.")


def describe(budgets):
    """Print per-model diagnostics and optional root-session settings; never edit global TOML."""
    models = {}
    for model, spec in model_catalog.MODELS.items():
        budget = budgets[model]
        models[model] = dict(
            **budget, codex_default=spec.codex_default, codex_max=spec.codex_max,
            api_context_window=spec.api_window, api_max_output=spec.api_max_output,
            api_input_with_full_output=spec.api_window - spec.api_max_output,
            codex_session_settings={
                "model_context_window": budget["planning_window"],
                "model_auto_compact_token_limit": budget["input_budget"],
                "model_auto_compact_token_limit_scope": "total",
            },
        )
    return dict(models=models, applied_to_host=False, unit="tokens",
                note="Router enforces estimates at planning time. Host compaction is not a billing guarantee.")


def estimate(task):
    if "estimated_input_tokens" not in task:
        return None
    value = task["estimated_input_tokens"]
    if not _positive(value):
        raise store.StoreError("estimated_input_tokens must be a positive integer when supplied")
    return value


def can_batch(group, extra, budget):
    current = group["estimated_input_tokens"]
    if current is None or extra is None:
        # Never silently count an unknown portion as zero.
        return current is None and extra is None and group["axes"]["context_volume"] != "high"
    return current + extra <= budget
