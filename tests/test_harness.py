import tempfile
import unittest
from pathlib import Path

from live_probe_harness import bootstrap_median_ci, percentile, summarize_series
from telephony_stats_analyzer import analyze_jsonl


class BenchmarkHarnessTests(unittest.TestCase):
    def test_percentiles_and_ci(self):
        vals = [100.0, 200.0, 300.0, 400.0, 500.0]
        self.assertEqual(percentile(vals, 50.0), 300.0)
        lo, hi = bootstrap_median_ci(vals, n_resamples=200, seed=7)
        self.assertLessEqual(lo, 300.0)
        self.assertGreaterEqual(hi, 300.0)

    def test_summarize_series_handles_errors(self):
        stats = summarize_series([100.0, 120.0, 140.0, 200.0], errors=1)
        self.assertEqual(stats["n_total"], 5)
        self.assertEqual(stats["n_ok"], 4)
        self.assertEqual(stats["error_rate_pct"], 20.0)
        self.assertGreaterEqual(stats["p99_ms"], stats["p95_ms"])
        self.assertGreaterEqual(stats["p95_ms"], stats["p90_ms"])
        self.assertGreaterEqual(stats["p90_ms"], stats["p50_ms"])

    def test_jsonl_analyzer(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "calls_raw.jsonl"
            p.write_text(
                '{"target":"A","ok":true,"total_transport_ms":110.0}\n'
                '{"target":"A","ok":true,"total_transport_ms":150.0}\n'
                '{"target":"A","ok":false,"total_transport_ms":null}\n',
                encoding="utf-8",
            )
            res = analyze_jsonl(p)
            self.assertEqual(res["A"]["n_ok"], 2)
            self.assertEqual(res["A"]["errors"], 1)
            self.assertEqual(res["A"]["p50_ms"], 130.0)


if __name__ == "__main__":
    unittest.main()
