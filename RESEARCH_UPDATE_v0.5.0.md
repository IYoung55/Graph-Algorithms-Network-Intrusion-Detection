# Research iteration v0.5.0 — Ivory Young
The existing study protocol and first thesis draft (v0.4.0) are retained unchanged. This addendum records new work, not a revised approved thesis or IRB protocol.

## Method and findings
The original question compares Random Forest and fixed thresholds on held-out synthetic scenarios. A retrospective secondary comparison applies logical OR to their saved predictions on the same 80 held-out source-window examples. See `outputs/ml_metrics_comparison_v0.5.0.csv`. The OR rule cannot reduce false positives relative to either constituent rule; it can improve recall at the expense of precision. This is exploratory, not an independent test or statistical significance analysis. The original 96.25% accuracy remains specific to the Random Forest synthetic experiment.

## Benchmark preparation
An adapter maps endpoint-bearing CICIDS-style exports to the graph schema and requires explicit timestamp format and timezone. Missing endpoint columns are rejected. Byte counts sum forward and backward packet lengths. Confirm capture provenance, timezone, label definitions and feature semantics before use. Future work must partition by independent capture periods, define mixed-window labels before analysis, fit only on training data and reserve an untouched test set. No actual benchmark or participant data were acquired. No IRB approval is claimed.

## Software evidence
The CLI ran on 35 synthetic flows (18 nodes, 22 edges). The local HTML dashboard supports filtering of combined review output. 19 automated tests passed; browser interaction and real benchmark ingestion remain unverified. Review flags are not confirmed attacks. No live deployment or real-world accuracy is claimed.
