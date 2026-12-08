#!/usr/bin/env python3
"""TaoBlueprint scoring engine.

Off-chain design tool for Bittensor subnet builders: score miners from
validator trait weights, clip outlier validators, split emissions
41/41/18 (miners/validators/owner), and model a dTAO-style alpha AMM.
No wallet, no chain calls, standard library only.
"""
from __future__ import annotations

import argparse
import json
import statistics
from dataclasses import dataclass, field

TRAITS = ("quality", "grounding", "latency", "uptime", "cost")
EMISSION_SPLIT = {"miners": 0.41, "validators": 0.41, "owner": 0.18}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


@dataclass
class Miner:
    name: str
    quality: float
    grounding: float
    latency: float
    uptime: float
    cost: float
    earned: float = field(default=0.0)

    def trait(self, name: str) -> float:
        return clamp(float(getattr(self, name)))


def normalize_weights(weights: dict[str, float]) -> dict[str, float]:
    raw = {t: max(0.0, float(weights.get(t, 0.0))) for t in TRAITS}
    total = sum(raw.values())
    if total <= 0:
        return {t: 1.0 / len(TRAITS) for t in TRAITS}
    return {t: v / total for t, v in raw.items()}


def score_miner(miner: Miner, weights: dict[str, float]) -> float:
    w = normalize_weights(weights)
    return sum(miner.trait(t) * w[t] for t in TRAITS)


def consensus_scores(
    miners: list[Miner],
    weights: dict[str, float],
    validator_views: list[list[float]] | None = None,
    clip: float = 0.15,
) -> list[float]:
    """Median-clip each miner's validator views, then average.

    One outlier validator cannot move a miner's consensus score by more
    than `clip` away from the median view.
    """
    base = [score_miner(m, weights) for m in miners]
    if not validator_views:
        return base
    out: list[float] = []
    for i in range(len(miners)):
        column = [clamp(view[i]) for view in validator_views]
        median = statistics.median(column)
        clipped = [max(median - clip, min(median + clip, v)) for v in column]
        out.append(sum(clipped) / len(clipped))
    return out


def distribute_emissions(
    miners: list[Miner], scores: list[float], emission_per_tempo: float
) -> dict[str, float]:
    """Credit miners their 41% share; return the full split."""
    miner_pool = emission_per_tempo * EMISSION_SPLIT["miners"]
    total = sum(scores)
    for miner, score in zip(miners, scores):
        miner.earned += miner_pool * (score / total if total > 0 else 1 / len(miners))
    return {k: emission_per_tempo * v for k, v in EMISSION_SPLIT.items()}


class AlphaPool:
    """Constant-product TAO/alpha pool (dTAO-style price discovery)."""

    def __init__(self, tao_reserve: float = 1000.0, alpha_reserve: float = 1000.0):
        if tao_reserve <= 0 or alpha_reserve <= 0:
            raise ValueError("reserves must be positive")
        self.tao = tao_reserve
        self.alpha = alpha_reserve

    @property
    def price(self) -> float:
        return self.tao / self.alpha

    def stake(self, tao_in: float) -> float:
        """Stake TAO in; returns alpha received. Price rises with demand."""
        if tao_in < 0:
            raise ValueError("stake cannot be negative")
        k = self.tao * self.alpha
        self.tao += tao_in
        new_alpha = k / self.tao
        received = self.alpha - new_alpha
        self.alpha = new_alpha
        return received


def health_flags(weights: dict[str, float], top_share: float) -> list[str]:
    w = normalize_weights(weights)
    flags: list[str] = []
    if w["grounding"] < 0.15:
        flags.append("LOW_GROUNDING: copycat miners can win on mirrored output")
    if w["cost"] + w["latency"] > 0.45:
        flags.append("SPEED_COST_DOMINANT: lazy thin work becomes profitable")
    if top_share > 0.22:
        flags.append("CONCENTRATION: top miner takes over 22% of miner emissions")
    return flags or ["HEALTHY: no mechanism red flags"]


SAMPLE_MINERS = [
    Miner("NovaMiner", 0.92, 0.88, 0.70, 0.97, 0.55),
    Miner("QuietGPU", 0.81, 0.74, 0.88, 0.93, 0.62),
    Miner("AtlasNode", 0.76, 0.90, 0.58, 0.99, 0.48),
    Miner("EchoWorks", 0.68, 0.61, 0.82, 0.88, 0.70),
    Miner("CopyCat", 0.92, 0.18, 0.70, 0.90, 0.66),   # mirrors NovaMiner, no proof
    Miner("LazyNode", 0.28, 0.15, 0.95, 0.80, 0.98),  # cheap and fast, thin work
]
DEFAULT_WEIGHTS = {"quality": 45, "grounding": 25, "latency": 15, "uptime": 10, "cost": 5}


def run_demo(tempos: int = 24, emission: float = 10.0) -> dict:
    miners = [Miner(m.name, m.quality, m.grounding, m.latency, m.uptime, m.cost)
              for m in SAMPLE_MINERS]
    pool = AlphaPool()
    prices = [pool.price]
    scores: list[float] = []
    for _ in range(tempos):
        scores = consensus_scores(miners, DEFAULT_WEIGHTS)
        distribute_emissions(miners, scores, emission)
        health = sum(scores) / len(scores)
        pool.stake(emission * (0.4 + health))
        prices.append(pool.price)
    total = sum(m.earned for m in miners) or 1.0
    ranked = sorted(miners, key=lambda m: m.earned, reverse=True)
    return {
        "tempos": tempos,
        "emission_per_tempo": emission,
        "leaderboard": [
            {"miner": m.name, "earned": round(m.earned, 4),
             "share": round(m.earned / total, 4)} for m in ranked
        ],
        "alpha_price_start": round(prices[0], 4),
        "alpha_price_end": round(prices[-1], 4),
        "flags": health_flags(DEFAULT_WEIGHTS, ranked[0].earned / total),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="TaoBlueprint mechanism simulator")
    parser.add_argument("--tempos", type=int, default=24)
    parser.add_argument("--emission", type=float, default=10.0)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.tempos, args.emission), indent=2))


if __name__ == "__main__":
    main()
