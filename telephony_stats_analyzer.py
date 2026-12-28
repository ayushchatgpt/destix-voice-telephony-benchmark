#!/usr/bin/env python3
"""
DestiX AI Empirical Telemetry JSONL Analyzer (v2.1.0)
===================================================
Reads raw per-probe or per-call telemetry JSONL logs (`calls_raw.jsonl`) produced
by `live_probe_harness.py` or a compatible logger and outputs distribution
statistics (N, Mean, Std, IQR, P50, P90, P95, P99, 95% Bootstrap CI, and Error Rate).

Usage:
  python telephony_stats_analyzer.py --input results_live/calls_raw.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

from live_probe_harness import summarize_series


def analyze_jsonl(path: Path, metric_field: str = "total_transport_ms") -> Dict[str, Dict[str, Any]]:
    buckets: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"values": [], "errors": 0})
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            target = str(row.get("target", "unknown"))
            val = row.get(metric_field)
            if val is None:
                val = row.get("ttfb_ms")
            if row.get("ok") and isinstance(val, (int, float)):
                buckets[target]["values"].append(float(val))
            else:
                buckets[target]["errors"] += 1

    return {
        target: summarize_series(data["values"], data["errors"])
        for target, data in buckets.items()
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze raw call telemetry JSONL logs")
    parser.add_argument("--input", required=True, help="Path to calls_raw.jsonl")
    parser.add_argument("--metric", default="total_transport_ms", help="Numeric latency field")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    summary = analyze_jsonl(Path(args.input), metric_field=args.metric)
    if args.json:
        print(json.dumps(summary, indent=2))
        return

    for target, stats in summary.items():
        print(
            f"{target:28s} | n={stats['n_ok']}/{stats['n_total']} "
            f"| p50={stats['p50_ms']}ms p90={stats['p90_ms']}ms "
            f"p95={stats['p95_ms']}ms p99={stats['p99_ms']}ms "
            f"| iqr={stats['iqr_ms']}ms | ci95=[{stats['ci95_low_ms']}, {stats['ci95_high_ms']}]"
        )


if __name__ == "__main__":
    main()
