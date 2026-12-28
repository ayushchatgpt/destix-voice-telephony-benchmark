# Measurement Scope, Protocol Boundaries & COI Disclosure (`v2.1.0`)

**Principal Investigator:** Ayush Meena ([destix@ayush.company](mailto:destix@ayush.company))  
**Organization:** DestiX AI ([https://ayush.company](https://ayush.company))  
**Concept DOI:** `10.5281/zenodo.24435850`  
**Erratum:** See [`ERRATUM_V2_1.md`](ERRATUM_V2_1.md)  
**Repository:** [https://github.com/ayushchatgpt/destix-voice-telephony-benchmark](https://github.com/ayushchatgpt/destix-voice-telephony-benchmark)

---

## 1. Conflict-of-Interest Disclosure & Scope Correction

DestiX AI commercially builds custom self-hosted AI voice and workflow systems. Because the author is the founder of DestiX AI, **this repository is a vendor-authored engineering toolkit, not an independent third-party audit**.

In **`v2.1.0`**, DestiX AI formally withdrew unsupported 2026 latency summary figures (`435 ms P50`, `580/610 ms P95`, `524,000 calls`, `99.4%` barge-in yield, and unverified vendor comparisons). What remains valid in this repository is strictly documented below:

1. **`live_probe_harness.py`:** Captures real DNS/TCP/TLS and HTTPS TTFB probes via `time.perf_counter_ns()`. It does **not** capture real PSTN SIP (`RFC 3261`) call setup or RTP (`RFC 3550`) voice media streams.
2. **`benchmark_latency.py`:** An illustrative analytical parameter demo (`THEORETICAL / NON-FIELD`), not empirical call telemetry. Note also that summing independent component draws ignores parallel ASR/LLM/TTS streaming overlaps.

---

## 2. Clean-Slate Turn Response Latency Specification (`2027 Protocol Horizon`)

For future empirical telephony evaluations (separate from the withdrawn 2026 summary numbers), DestiX AI adopts direct end-to-end **Turn Response Latency (`L_turn = t_7 - t_0`)** rather than reconstructed additive sums:

- **`t_0`:** Annotated reference acoustic end-of-turn (EOT) boundary from the pre-recorded test corpus.
- **`t_7`:** First verified speech-bearing audio output frame arriving at the caller-side receive sink (distinguished from RTP keepalive/comfort-noise packets), keeping signed `L_turn < 0` premature interruptions un-clipped.
- **Trace-Span Decomposition:** Sub-stage intervals (uplink RTP media transit, VAD endpointing, ASR trigger, LLM first clause, TTS first chunk, downlink RTP media transit) are measured as a dependency graph rather than assumed non-overlapping sums.

---

## 3. Statistical & Failure-Reporting Standards

All raw logs analyzed by `telephony_stats_analyzer.py` and `live_probe_harness.py` must preserve:
- **`n_total`, `n_ok`, `errors`, `error_rate_pct`** (errors never silently dropped)
- **`mean_ms`, `std_ms`, `iqr_ms`**
- **`p50_ms`, `p90_ms`, `p95_ms`, `p99_ms`** (`P99` reported purely as exploratory unless session counts justify tail precision)
- **`ci95_low_ms`, `ci95_high_ms`** (bootstrap 95% confidence bounds)
