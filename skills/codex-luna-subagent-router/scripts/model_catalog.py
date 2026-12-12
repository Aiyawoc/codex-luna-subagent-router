"""Current Worker routes and published limits. Ordered from Luna to Astra."""
from __future__ import annotations

from typing import NamedTuple


class Model(NamedTuple):
    tier: str
    efforts: tuple[str, ...]
    codex_default: int
    codex_max: int = 872_000
    api_standard_input: int = 272_000
    api_window: int = 1_050_000
    api_max_output: int = 128_000


# Codex bundled catalog codex-rs/models-manager/models.json (blob 4a770ec9)
# and individual OpenAI API model cards, checked 2026-12-12. The API window
# must never be used as a Codex configuration value.
LUNA = "gpt-6-luna"
TERRA = "gpt-6.1-terra"
SOL = "gpt-6.2-sol"
ASTRA = "gpt-6.3-astra"
MODELS = {
    LUNA: Model("luna", ("low", "medium", "high", "xhigh", "max"), 272_000),
    TERRA: Model("terra", ("max",), 500_000),
    SOL: Model("sol", ("medium", "high", "xhigh", "max"), 500_000),
    ASTRA: Model("astra", ("high", "xhigh", "max"), 272_000),
}
BY_TIER = {spec.tier: model for model, spec in MODELS.items()}
PAIRS = tuple((model, effort) for model, spec in MODELS.items() for effort in spec.efforts)
