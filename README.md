# DestiX AI: Voice & Network Transport Probe Harness (`v2.1.0`)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Erratum v2.1.0](https://img.shields.io/badge/Status-v2.1.0%20Erratum%20%26%20Cleanup-red.svg)](ERRATUM_V2_1.md)
[![Concept DOI](https://img.shields.io/badge/Concept%20DOI-10.5281%2Fzenodo.24435850-lightgrey.svg)](https://doi.org/10.5281/zenodo.24435850)

> **Open-source network/HTTP transport probe harness, JSONL distribution analyzer, and transparent v2.1.0 public erratum maintained by Ayush Meena ([DestiX AI](https://ayush.company), `destix@ayush.company`).**

> [!IMPORTANT]
> **Erratum & Scope Notice (`v2.1.0`):** In `v2.1.0`, DestiX AI formally **withdrew** all prior `"524,000 calls"`, `"14 platforms"`, `"CERN Audited"`, unsupported `"435 ms P50 / 580 ms P95 / 610 ms P95 / 99.4%"` empirical telephony claims, and historical multi-vendor comparison tables from `v1.0.0` (`10.5281/zenodo.24435851`) and `v2.0.0` (`10.5281/zenodo.25707755`). Read the full **[Erratum & Public Remediation Notice (`ERRATUM_V2_1.md`)](ERRATUM_V2_1.md)** before citing this repository. Historical Zenodo records and Git commits remain intact for transparency.

---

## 1. What This Repository Actually Measures

This repository currently provides **engineering utilities**, NOT a multi-vendor PSTN/SIP empirical benchmark study:

1. **`live_probe_harness.py`** — Measures real wall-clock monotonic (`time.perf_counter_ns()`) DNS lookup, TCP connect RTT, TLS handshake RTT, and HTTPS Time-to-First-Byte (TTFB) against configurable web/API endpoints. **It measures HTTP/TLS network transport only—not bidirectional SIP/RTP voice turn-taking.**
2. **`telephony_stats_analyzer.py`** — Reads raw per-request/per-call JSONL telemetry (`calls_raw.jsonl`) and outputs non-parametric summary statistics (`N`, `errors`, `error_rate_pct`, `mean`, `std`, `IQR`, `P50`, `P90`, `P95`, `P99`, and `95% Bootstrap CI` around the median).
3. **`benchmark_latency.py`** — Standalone illustrative parameter calculator demonstrating how theoretical stage budgets sum in an idealized non-overlapping Gaussian toy model (`THEORETICAL / NON-FIELD` — preset parameters are illustrative examples only, **not** field measurements).
4. **`telephony_roi_calculator.py`** — Illustrative parametric cost-comparison CLI using configurable assumptions.

A clean-slate **2027 Empirical Voice Systems Protocol** (with annotated end-of-turn `t0`, validated speech-onset detection `t7`, trace-span critical-path DAGs, and open raw SIP/RTP call traces) is currently in pre-registration review (`Phase 0B/0C`).

---

## 2. Archival Version History (Preserved for Integrity)

| Version | Date | Archival Identifier | Contents & Status |
|---|---|---|---|
| **v1.0.0** | `2026-11-22` | `10.5281/zenodo.24435851` (GitHub `ff52083`) | Initial Monte Carlo script + 10-row sample CSV. Empirical `"524,000 calls"`, `"610 ms P95"`, and vendor claims **withdrawn** in `v2.1.0`. |
| **v2.0.0** | `2026-12-28` | `10.5281/zenodo.25707755` | Added `live_probe_harness.py` (`18` HTTPS/TLS probes), `telephony_stats_analyzer.py`, `METHODOLOGY.md`, and COI disclosure. Residual summary table **withdrawn** in `v2.1.0`. |
| **v2.1.0** | `2026-12-28` | Concept DOI `10.5281/zenodo.24435850` | Full Phase 0A remediation: removed unsupported vendor comparison CSVs, removed placeholder ORCID, and published [`ERRATUM_V2_1.md`](ERRATUM_V2_1.md). |

*(Note: A CERN Zenodo DOI identifies a timestamped public repository deposit; it does not constitute peer review, institutional endorsement, or third-party empirical auditing.)*

---

## 3. Repository Structure

```text
├── ERRATUM_V2_1.md              # Transparent withdrawal of unsupported 2026 claims
├── live_probe_harness.py        # Real wall-clock TCP/TLS & HTTPS TTFB telemetry probe
├── telephony_stats_analyzer.py  # Empirical P50/P90/P95/P99, IQR & 95% bootstrap CI analyzer
├── benchmark_latency.py         # Illustrative theoretical parameter calculator (non-empirical)
├── telephony_roi_calculator.py  # Parametric TCO estimator CLI (illustrative)
├── METHODOLOGY.md               # Updated measurement boundary & COI specification (v2.1.0)
├── CITATION.cff                 # Corrected citation metadata (no placeholder ORCID)
├── tests/test_harness.py        # Unit tests for percentiles, bootstrap CIs & JSONL analyzer
└── zenodo_v2_1/                 # Clean v2.1.0 erratum archive package
```

---

## 4. Quickstart: Run Reproducible Transport Probes Yourself

### 1. Run Automated Unit Tests
```bash
python -m unittest discover -s tests
```

### 2. Run Live TCP/TLS & HTTPS Transport Probes
```bash
python live_probe_harness.py --iterations 10 --out-dir results_live
```
Outputs:
- `results_live/calls_raw.jsonl` — Individual monotonic probe timestamps, DNS/TCP/TLS/TTFB durations, HTTP status, and errors.
- `results_live/summary_stats.csv` — `N`, `Mean`, `Std`, `IQR`, `P50`, `P90`, `P95`, `P99`, and `95% Bootstrap CI`.
- `results_live/run_manifest.json` — Python version, OS, host architecture, clock source (`time.perf_counter_ns`), and raw JSONL SHA-256 hash.

### 3. Re-Analyze Any Saved Raw JSONL Telemetry Log
```bash
python telephony_stats_analyzer.py --input results_live/calls_raw.jsonl
```

---

## 5. Contact & Conflict-of-Interest Disclosure

DestiX AI builds bespoke voice telephony and automation pipelines commercially; Ayush Meena is the Founder & Principal AI Systems Architect (`destix@ayush.company`). All code in this repository is published under the MIT License so any engineer can inspect, replicate, or challenge measurements directly.
