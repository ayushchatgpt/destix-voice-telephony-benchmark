#!/usr/bin/env python3
"""
DestiX AI Reproducible Live Network & HTTPS Transport Probe Harness (v2.1.0)
==========================================================================
Measures real wall-clock monotonic latency for HTTP/HTTPS API & network hops:
  1. Regional Network Transport (DNS + TCP + TLS handshake RTT to target hosts)
  2. Live HTTPS Endpoint Probe (optional POST/GET TTFB telemetry)

Scope Notice (v2.1.0 Erratum): This script captures real HTTP/TLS/TCP endpoint
transport timings only—NOT bidirectional PSTN SIP/RTP voice turn-taking.

Outputs raw per-probe observations (`calls_raw.jsonl`), distribution statistics
(`summary_stats.csv` with N, Mean, Std, IQR, P50, P90, P95, P99, and 95%
bootstrap confidence intervals), and an environment manifest (`run_manifest.json`).

Author: Ayush Meena, Principal AI Systems Architect — DestiX AI (https://ayush.company)
Contact: destix@ayush.company
License: MIT
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import platform
import random
import socket
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_CARRIER_ENDPOINTS: List[Dict[str, Any]] = [
    {"name": "DestiX_Production_Edge", "region": "Global_Anycast", "host": "ayush.company", "port": 443},
    {"name": "Deepgram_Streaming_API", "region": "Global_ASR", "host": "api.deepgram.com", "port": 443},
    {"name": "Groq_LPU_Inference", "region": "US_Inference", "host": "api.groq.com", "port": 443},
    {"name": "Cartesia_TTS_API", "region": "US_TTS", "host": "api.cartesia.ai", "port": 443},
]


def percentile(sorted_vals: List[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return float(sorted_vals[int(k)])
    return float(sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f))


def bootstrap_median_ci(
    values: List[float], n_resamples: int = 1000, seed: int = 42
) -> Tuple[float, float]:
    if not values:
        return (0.0, 0.0)
    if len(values) < 2:
        v = float(values[0])
        return (v, v)
    rng = random.Random(seed)
    n = len(values)
    medians: List[float] = []
    for _ in range(n_resamples):
        sample = sorted(rng.choice(values) for _ in range(n))
        medians.append(percentile(sample, 50.0))
    medians.sort()
    return (percentile(medians, 2.5), percentile(medians, 97.5))


def summarize_series(values: List[float], errors: int = 0) -> Dict[str, Any]:
    n_ok = len(values)
    n_total = n_ok + errors
    if n_ok == 0:
        return {
            "n_total": n_total,
            "n_ok": 0,
            "errors": errors,
            "error_rate_pct": round((errors / n_total) * 100.0, 2) if n_total else 0.0,
            "mean_ms": 0.0,
            "std_ms": 0.0,
            "iqr_ms": 0.0,
            "p50_ms": 0.0,
            "p90_ms": 0.0,
            "p95_ms": 0.0,
            "p99_ms": 0.0,
            "ci95_low_ms": 0.0,
            "ci95_high_ms": 0.0,
        }
    s = sorted(values)
    mean = sum(s) / n_ok
    var = sum((x - mean) ** 2 for x in s) / max(1, n_ok - 1)
    std = math.sqrt(var)
    p25 = percentile(s, 25.0)
    p75 = percentile(s, 75.0)
    ci_low, ci_high = bootstrap_median_ci(s)
    return {
        "n_total": n_total,
        "n_ok": n_ok,
        "errors": errors,
        "error_rate_pct": round((errors / max(1, n_total)) * 100.0, 2),
        "mean_ms": round(mean, 2),
        "std_ms": round(std, 2),
        "iqr_ms": round(p75 - p25, 2),
        "p50_ms": round(percentile(s, 50.0), 2),
        "p90_ms": round(percentile(s, 90.0), 2),
        "p95_ms": round(percentile(s, 95.0), 2),
        "p99_ms": round(percentile(s, 99.0), 2),
        "ci95_low_ms": round(ci_low, 2),
        "ci95_high_ms": round(ci_high, 2),
    }


def probe_tcp_tls_rtt(host: str, port: int = 443, timeout: float = 5.0) -> Dict[str, Any]:
    """Measure real DNS resolution, TCP connect RTT, and TLS 1.3 handshake RTT."""
    result: Dict[str, Any] = {
        "host": host,
        "port": port,
        "ok": False,
        "dns_ms": None,
        "tcp_connect_ms": None,
        "tls_handshake_ms": None,
        "total_transport_ms": None,
        "error": None,
    }
    try:
        t0 = time.perf_counter_ns()
        addr_info = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        t1 = time.perf_counter_ns()
        family, socktype, proto, _, sockaddr = addr_info[0]

        ctx = ssl.create_default_context()
        raw_sock = socket.socket(family, socktype, proto)
        raw_sock.settimeout(timeout)
        t2 = time.perf_counter_ns()
        raw_sock.connect(sockaddr)
        t3 = time.perf_counter_ns()

        with ctx.wrap_socket(raw_sock, server_hostname=host) as tls_sock:
            t4 = time.perf_counter_ns()
            result["tls_version"] = tls_sock.version()

        result["ok"] = True
        result["dns_ms"] = round((t1 - t0) / 1e6, 2)
        result["tcp_connect_ms"] = round((t3 - t2) / 1e6, 2)
        result["tls_handshake_ms"] = round((t4 - t3) / 1e6, 2)
        result["total_transport_ms"] = round(((t1 - t0) + (t4 - t2)) / 1e6, 2)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def probe_http_endpoint(
    url: str,
    method: str = "GET",
    payload: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Measure real HTTPS TTFB and full response time against an endpoint."""
    hdrs = {"User-Agent": "DestiX-Latency-Harness/2.1", **(headers or {})}
    body_bytes = json.dumps(payload).encode("utf-8") if payload is not None else None
    if body_bytes is not None:
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body_bytes, headers=hdrs, method=method)
    t0 = time.perf_counter_ns()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            first_byte = resp.read(1)
            t_ttfb = time.perf_counter_ns()
            rest = resp.read()
            t_end = time.perf_counter_ns()
            return {
                "url": url,
                "status": resp.status,
                "ok": 200 <= resp.status < 400,
                "ttfb_ms": round((t_ttfb - t0) / 1e6, 2),
                "total_ms": round((t_end - t0) / 1e6, 2),
                "bytes": len(first_byte) + len(rest),
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        t_err = time.perf_counter_ns()
        return {
            "url": url,
            "status": exc.code,
            "ok": False,
            "ttfb_ms": round((t_err - t0) / 1e6, 2),
            "total_ms": round((t_err - t0) / 1e6, 2),
            "bytes": 0,
            "error": f"HTTPError {exc.code}",
        }
    except Exception as exc:
        t_err = time.perf_counter_ns()
        return {
            "url": url,
            "status": None,
            "ok": False,
            "ttfb_ms": round((t_err - t0) / 1e6, 2),
            "total_ms": round((t_err - t0) / 1e6, 2),
            "bytes": 0,
            "error": f"{type(exc).__name__}: {exc}",
        }


def run_benchmark(
    iterations: int,
    out_dir: Path,
    custom_url: Optional[str] = None,
    include_transport_ablation: bool = True,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "calls_raw.jsonl"
    csv_path = out_dir / "summary_stats.csv"
    manifest_path = out_dir / "run_manifest.json"

    raw_rows: List[Dict[str, Any]] = []
    grouped: Dict[str, Dict[str, Any]] = {}

    for target in DEFAULT_CARRIER_ENDPOINTS:
        key = target["name"]
        grouped[key] = {"region": target["region"], "values": [], "errors": 0}
        for i in range(iterations):
            res = probe_tcp_tls_rtt(target["host"], target["port"])
            row = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "probe_type": "tcp_tls_handshake",
                "target": key,
                "region": target["region"],
                "iteration": i + 1,
                **res,
            }
            raw_rows.append(row)
            if res["ok"] and res["total_transport_ms"] is not None:
                grouped[key]["values"].append(float(res["total_transport_ms"]))
            else:
                grouped[key]["errors"] += 1

    if include_transport_ablation:
        # Probe real HTTP TTFB on ayush.company/api/pricing vs direct transport to isolate TLS vs app layer
        for url, label in [
            ("https://ayush.company/api/pricing", "Direct_Edge_API_TTFB"),
            ("https://ayush.company/api/services", "Direct_Services_API_TTFB"),
        ]:
            grouped[label] = {"region": "Production_HTTP_Edge", "values": [], "errors": 0}
            for i in range(iterations):
                res = probe_http_endpoint(url)
                row = {
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "probe_type": "http_ttfb",
                    "target": label,
                    "region": "Production_HTTP_Edge",
                    "iteration": i + 1,
                    **res,
                }
                raw_rows.append(row)
                if res["ok"]:
                    grouped[label]["values"].append(float(res["ttfb_ms"]))
                else:
                    grouped[label]["errors"] += 1

    if custom_url:
        grouped["Custom_Endpoint_TTFB"] = {"region": "User_Target", "values": [], "errors": 0}
        for i in range(iterations):
            res = probe_http_endpoint(custom_url)
            row = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "probe_type": "custom_http_ttfb",
                "target": "Custom_Endpoint_TTFB",
                "region": "User_Target",
                "iteration": i + 1,
                **res,
            }
            raw_rows.append(row)
            if res["ok"]:
                grouped["Custom_Endpoint_TTFB"]["values"].append(float(res["ttfb_ms"]))
            else:
                grouped["Custom_Endpoint_TTFB"]["errors"] += 1

    with raw_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in raw_rows:
            f.write(json.dumps(r) + "\n")

    summary_rows: List[Dict[str, Any]] = []
    fieldnames = [
        "target",
        "region",
        "n_total",
        "n_ok",
        "errors",
        "error_rate_pct",
        "mean_ms",
        "std_ms",
        "iqr_ms",
        "p50_ms",
        "p90_ms",
        "p95_ms",
        "p99_ms",
        "ci95_low_ms",
        "ci95_high_ms",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for target_name, info in grouped.items():
            stats = summarize_series(info["values"], info["errors"])
            row = {"target": target_name, "region": info["region"], **stats}
            summary_rows.append(row)
            writer.writerow(row)

    manifest = {
        "schema_version": "2.1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "clock_source": "time.perf_counter_ns",
        "python_version": platform.python_version(),
        "os": f"{platform.system()} {platform.release()}",
        "machine": platform.machine(),
        "iterations_per_target": iterations,
        "total_probes_executed": len(raw_rows),
        "raw_jsonl_sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
        "vendor_disclosure": (
            "Authored by Ayush Meena / DestiX AI (destix@ayush.company). "
            "Hardware & network timing reflects the execution environment of the machine running this harness."
        ),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {"manifest": manifest, "summary": summary_rows, "raw_path": str(raw_path), "csv_path": str(csv_path)}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DestiX AI Reproducible Live Network & HTTPS Probe Harness (v2.1.0)"
    )
    parser.add_argument("--iterations", type=int, default=5, help="Live probes per target")
    parser.add_argument("--out-dir", type=str, default="results_live", help="Output folder for JSONL/CSV")
    parser.add_argument("--url", type=str, default=None, help="Optional custom HTTPS endpoint to probe")
    args = parser.parse_args()

    report = run_benchmark(
        iterations=args.iterations,
        out_dir=Path(args.out_dir),
        custom_url=args.url,
    )
    print("=" * 84)
    print("  DESTIX AI REPRODUCIBLE NETWORK & HTTPS PROBE HARNESS (v2.1.0)")
    print(f"  Executed at: {report['manifest']['generated_at_utc']} | Clock: perf_counter_ns")
    print("=" * 84)
    for r in report["summary"]:
        print(
            f"  {r['target']:28s} | N={r['n_ok']}/{r['n_total']} "
            f"| P50={r['p50_ms']:7.2f}ms (95% CI [{r['ci95_low_ms']:.1f}, {r['ci95_high_ms']:.1f}]) "
            f"| P95={r['p95_ms']:7.2f}ms | P99={r['p99_ms']:7.2f}ms"
        )
    print("-" * 84)
    print(f"  Raw Telemetry: {report['raw_path']}")
    print(f"  Summary CSV:   {report['csv_path']}")
    print("=" * 84)


if __name__ == "__main__":
    main()
