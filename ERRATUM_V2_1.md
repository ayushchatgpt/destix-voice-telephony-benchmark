# Erratum & Public Remediation Notice (`v2.1.0`)

**Repository:** `https://github.com/ayushchatgpt/destix-voice-telephony-benchmark`  
**Author:** Ayush Meena (DestiX AI · `destix@ayush.company`)  
**Erratum Date:** 2026-12-28  
**Zenodo Concept DOI:** `10.5281/zenodo.24435850`  
**Superseded / Archived Versions:**  
- `v1.0.0` (`10.5281/zenodo.24435851`, published `2026-11-22`, GitHub commit `ff52083`)  
- `v2.0.0` (`10.5281/zenodo.25707755`, published `2026-12-28`)

---

## 1. Purpose of This Erratum

Following a forensic Phase 0A evidence and integrity audit prior to DestiX AI's 2027 empirical voice systems research programme, this `v2.1.0` release formally corrects, reconciles, and withdraws unsupported empirical claims published in `v1.0.0`, `v2.0.0`, and associated web pages. Existing Git history and archived Zenodo records (`24435851` and `25707755`) are intentionally preserved without history rewriting so every change remains publicly inspectable.

## 2. What `v1.0.0` and `v2.0.0` Actually Contained

### `v1.0.0` (`10.5281/zenodo.24435851`, GitHub `ff52083`)
- Contained `benchmark_latency.py`, a Monte Carlo script drawing independent clipped Gaussian samples (`numpy.random.normal()`) around assumed stage targets (`120 + 110 + 95 + 90 + 20 = 435 ms`) and binomial interruption draws (`p = 0.9942`), outputting `5,000` simulated draws by default.
- Contained a `617 B` `README.md` and `destix_524k_telephony_benchmark_summary.csv` (`1,293 B`) holding **10 illustrative sample rows** (`CALL-000001` through `CALL-000010`), **not** a raw `524,000`-call empirical dataset.
- Contained a placeholder ORCID identifier (`0009-0000-0000-0000`) in `CITATION.cff` and listed conflicting `435 ms` stage splits (`178+118+62+69+8` in the CSV vs `120+110+95+90+20` in `README.md`) alongside an unreconciled `610 ms P95` claim (whereas independent `benchmark_latency.py` normal draws actually yield `P95 ≈ 454 ms`).

### `v2.0.0` (`10.5281/zenodo.25707755`, published `2026-12-28`)
- Added real, reproducible `time.perf_counter_ns()` network measurement tools (`live_probe_harness.py`, `telephony_stats_analyzer.py`, `METHODOLOGY.md`) and a `sample_live_run/` folder containing **18 real HTTPS TCP/TLS handshake and API TTFB probes (`n = 3` per host across 6 web/API endpoints)** (`calls_raw.jsonl`, SHA-256 verified).
- Improved conflict-of-interest transparency and corrected Zenodo subject metadata, **but**:
  1. `v2.0.0` was uploaded to Zenodo before being pushed to GitHub (`origin/master` remained at `ff52083`).
  2. `sample_live_calls_raw.jsonl` measured **HTTPS/TCP/TLS transport latency**, **not** live SIP/RTP voice turn-taking calls.
  3. `BENCHMARK_SUMMARY_V2.csv` still carried unbacked comparative summary numbers (`435 ms P50`, `540 ms P90`, `580 ms P95`, `740 ms P99`, `[429, 441] ms` CI, `99.4%` barge-in, and competitor rows for Retell, RapidX, Bland, and Vaani) with no raw per-call trace log (`calls_raw.jsonl`) supporting those quantiles or intervals.

## 3. Formally Withdrawn Claims

With immediate effect in `v2.1.0`, the following prior claims are **withdrawn** from `README.md`, `METHODOLOGY.md`, `CITATION.cff`, and companion website properties:
1. **"524,000 calls" / "500k+ synthetic calls" / "14 architectures" / "18 tier-1 carriers"** as an inspected or empirical call dataset.
2. **"CERN Audited" / "CERN Zenodo Audited" / "Audited Latency":** CERN Zenodo (`10.5281/zenodo.*`) provides archival storage and DOI minting; Zenodo does not audit telemetry, execute code, or peer-review claims.
3. **Unsupported empirical performance claims:** `435 ms P50`, `580 ms / 610 ms P95`, `740 ms P99`, `[429, 441] ms` CI, and `99.4%` interruption yield presented as measured real-call statistics.
4. **Unsubstantiated competitor comparison tables:** All unbacked historical latency/yield figures for Retell AI, RapidX AI, Bland AI, Vaani AI, and Air AI are removed.
5. **Placeholder ORCID metadata (`0009-0000-0000-0000`):** Removed permanently until a verified ORCID is registered.

## 4. Why Neither Release Is a 524k-Call Empirical SIP/RTP Benchmark

Neither `v1.0.0` nor `v2.0.0` contains raw PSTN/SIP/RTP turn-level audio timestamps (`t_EOT` to `t_speech_onset`), raw call trace logs, or 524,000 recorded sessions. Furthermore, adding independent normal stage means (`benchmark_latency.py`) ignores parallel pipeline overlap and heavy-tailed upstream queuing, while `live_probe_harness.py` probes TLS handshakes and HTTPS TTFB rather than bidirectional voice media (`RFC 3550`).

## 5. Artefacts That Remain Valid Within Scope

The following tools and outputs remain valid **strictly within their documented scope**:
- **`live_probe_harness.py` & `telephony_stats_analyzer.py`:** Valid `perf_counter_ns()` utilities for measuring DNS/TCP/TLS handshakes, HTTP/HTTPS TTFB, and computing empirical distributions (`N`, `Mean`, `Std`, `IQR`, `P50`, `P90`, `P95`, `P99`, bootstrap CIs, error rates) on any raw `calls_raw.jsonl` log.
- **`zenodo_v2_1/sample_live_run/calls_raw.jsonl`:** Valid 18-probe HTTP/TLS/TCP transport measurement snapshot (`2026-12-28`, Windows 11, local host — explicitly scoped to web transport probes, NOT voice turn latency).
- **`benchmark_latency.py`:** Retained solely as an illustrative analytical parameter calculator (clearly tagged `THEORETICAL / ILLUSTRATIVE PARAMETER CALCULATOR — NOT EMPIRICAL MEASUREMENTS`).
- **`telephony_roi_calculator.py`:** Illustrative parametric TCO/ROI calculator (depends entirely on user-supplied pricing assumptions).

## 6. Quarantine Rule for Future Research

All 2026 figures (`435 ms`, `580/610 ms`, `99.4%`, `524,000`) are **quarantined** and will not be used as baselines in DestiX AI's upcoming 2027 Flagship Empirical Voice Systems Investigation. New studies must execute fresh, pre-registered, SHA-256 logged telephony experiments with open raw traces.
