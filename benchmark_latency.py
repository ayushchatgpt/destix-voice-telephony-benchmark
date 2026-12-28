#!/usr/bin/env python3
"""
DestiX AI Analytical Stage-Budget Calculator & JSONL Analyzer (v2.1.0)
====================================================================
IMPORTANT ERRATUM NOTICE (v2.1.0):
Preset parameter values in this file are purely ILLUSTRATIVE THEORETICAL EXAMPLES
from an exploratory 2026 timing budget exercise. Per ERRATUM_V2_1.md, those preset
numbers are NOT empirical measurements of real phone calls, and simple linear
addition of stage draws ignores pipeline streaming overlap.

Two explicit modes:
  1. `--input <calls_raw.jsonl>`: Analyzes empirical JSONL logs with
     P50, P90, P95, P99, IQR, and 95% bootstrap confidence intervals.
  2. Default illustrative mode: Computes an analytical parameter-budget toy sum
     explicitly marked as theoretical / non-empirical.

To capture real wall-clock network/HTTPS transport telemetry, run `live_probe_harness.py`.

Author: Ayush Meena — DestiX AI (https://ayush.company, destix@ayush.company)
License: MIT
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

import numpy as np

from live_probe_harness import summarize_series
from telephony_stats_analyzer import analyze_jsonl


ILLUSTRATIVE_PARAMETER_BUDGET_MS: Dict[str, Dict[str, float]] = {
    "illustrative_vad_hangover_param": {"loc": 120.0, "scale": 4.5, "min": 110.0, "max": 145.0},
    "illustrative_asr_final_param": {"loc": 110.0, "scale": 6.0, "min": 98.0, "max": 135.0},
    "illustrative_llm_ttft_param": {"loc": 95.0, "scale": 7.0, "min": 80.0, "max": 125.0},
    "illustrative_tts_chunk_param": {"loc": 90.0, "scale": 5.0, "min": 80.0, "max": 115.0},
    "illustrative_rtp_media_param": {"loc": 20.0, "scale": 2.0, "min": 15.0, "max": 32.0},
}


def run_analytical_model(num_samples: int = 5000, proxy_bridge_hop_ms: float = 0.0, seed: int = 42):
    rng = np.random.default_rng(seed)
    stages = {}
    for name, cfg in ILLUSTRATIVE_PARAMETER_BUDGET_MS.items():
        vals = rng.normal(loc=cfg["loc"], scale=cfg["scale"], size=num_samples)
        vals = np.clip(vals, cfg["min"], cfg["max"])
        stages[name] = vals

    proxy_vals = (
        np.clip(rng.normal(loc=proxy_bridge_hop_ms, scale=proxy_bridge_hop_ms * 0.15, size=num_samples), 0.0, proxy_bridge_hop_ms * 2.5)
        if proxy_bridge_hop_ms > 0
        else np.zeros(num_samples)
    )

    total = sum(stages.values()) + proxy_vals
    stats = summarize_series([float(x) for x in total])

    print("=" * 82)
    print("  ILLUSTRATIVE ANALYTICAL PARAMETER SUM (NON-EMPIRICAL / ERRATUM V2.1.0)")
    print("  WARNING: Theoretical toy model only — NOT real SIP/RTP voice call data.")
    print(f"  Monte Carlo Draws: {num_samples:,} | Simulated Proxy Hop: {proxy_bridge_hop_ms:.1f} ms")
    print("=" * 82)
    for name, vals in stages.items():
        s = summarize_series([float(x) for x in vals])
        print(f"  {name:34s} | P50={s['p50_ms']:6.1f}ms | P95={s['p95_ms']:6.1f}ms | IQR={s['iqr_ms']:5.1f}ms")
    if proxy_bridge_hop_ms > 0:
        ps = summarize_series([float(x) for x in proxy_vals])
        print(f"  {'simulated_proxy_bridge_hop':34s} | P50={ps['p50_ms']:6.1f}ms | P95={ps['p95_ms']:6.1f}ms | IQR={ps['iqr_ms']:5.1f}ms")
    print("-" * 82)
    print(
        f"  Analytical Toy Sum: P50={stats['p50_ms']}ms "
        f"(95% CI [{stats['ci95_low_ms']}, {stats['ci95_high_ms']}]) | "
        f"P90={stats['p90_ms']}ms | P95={stats['p95_ms']}ms | P99={stats['p99_ms']}ms"
    )
    print("=" * 82)
    return stats


def main():
    parser = argparse.ArgumentParser(description="DestiX AI JSONL Latency Analyzer & Illustrative Budget Tool")
    parser.add_argument("--input", type=str, default=None, help="Path to empirical calls_raw.jsonl log")
    parser.add_argument("--samples", type=int, default=5000, help="Illustrative Monte Carlo sample count")
    parser.add_argument("--proxy-hop-ms", type=float, default=0.0, help="Simulated proxy hop in ms")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    args = parser.parse_args()

    if args.input:
        summary = analyze_jsonl(Path(args.input))
        print(json.dumps(summary, indent=2))
    else:
        run_analytical_model(
            num_samples=args.samples,
            proxy_bridge_hop_ms=args.proxy_hop_ms,
            seed=args.seed,
        )


if __name__ == "__main__":
    main()
