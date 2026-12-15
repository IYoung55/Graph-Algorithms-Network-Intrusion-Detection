# Graph Algorithms for Network Intrusion Detection — Milestone 6

**Version v0.6.0 | Full Sail University CSMS | Ivory Young**

This Python research prototype loads network-flow CSV files, builds a directed communication graph, computes node centrality, and exports heuristic review alerts. Milestone 3 retains fixed UTC time-window summaries and per-source median-baseline comparisons and adds a separate offline Random Forest experiment using graph features. **Alerts are not proof of malicious activity.** The included data is synthetic; there is no real-time packet capture or validated CICIDS2017 evaluation.

## Run on Windows (PowerShell)
```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH="src"
python -m graph_ids --input data/sample_flows.csv --window-minutes 5
python -m graph_ids.ml
python -m unittest discover -s tests -v
```

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m graph_ids --input data/sample_flows.csv --window-minutes 5
PYTHONPATH=src python -m graph_ids.ml
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Generated outputs
- `outputs/network_graph.png`: communication graph with red review-flagged sources
- `outputs/node_metrics.csv`: node degree metrics
- `outputs/review_alerts.csv`: original full-dataset heuristic flags
- `outputs/window_metrics.csv`: per-source, per-window traffic summary and flags
- `outputs/window_alerts.csv`: flagged time-window records and explanations

## CSV schema
`timestamp,src_ip,dst_ip,protocol,bytes,dst_port`

## Options
`--destination-threshold 5 --port-threshold 6 --window-minutes 5 --baseline-multiplier 2.0`

Baseline compares each source's window flow count with its median across **observed windows** only. Missing inactive windows are not imputed; this is an exploratory heuristic, not a statistically calibrated detector. Use authorized data only.

## GitHub release
Commit and push files to your existing repository, then create tag `v0.6.0` and attach the ZIP to the release. Capture a screenshot, update your project board, and send the release link to your advisor. No GitHub actions or advisor messages have been sent automatically.

## Milestone 3 offline experiment
Run `python -m graph_ids.ml` with PYTHONPATH set to src. This generates 40 synthetic scenarios, each containing eight source-window examples (320 total). A seeded group split holds out 10 scenarios (80 examples); 30 scenarios (240 examples) train the Random Forest. Graph features are computed separately within each scenario. Source IP and scenario identifiers are excluded from model features. The same synthetic hosts and generation rules recur across scenarios; this is not an unseen-host or real-world evaluation. Labels are assigned by the simulator, not inferred from actual attacks. The offline evaluation is separate from the integrated CLI review pipeline.

Outputs: synthetic_labeled_flows.csv, ml_features.csv, ml_predictions.csv, ml_metrics.csv, ml_confusion_matrix.png, ml_feature_importance.png. The fixed-threshold comparison uses destination and port counts only, not the median baseline.

Observed synthetic holdout: Random Forest accuracy 96.25%, precision 100%, recall 85%, F1 91.89%; fixed threshold accuracy 65%, precision 39.47%, recall 75%, F1 51.72%. All 13 automated tests passed in the build environment. These scores reflect simulator assumptions, not real attack detection.

## Milestone 4 additions (v0.4.0)
The main CLI now exports `combined_review.csv`, combining a synthetic-trained Random Forest flag with fixed destination/port thresholds using OR. It does not use input labels as truth. This experimental model is retrained on synthetic scenarios each run; its flags are not calibrated or validated on real traffic. The original offline experiment remains available. Research protocol and preliminary findings are in `research/`. Prior Milestone 3 results are retained. See Milestone 5 additions below.

## Milestone 5 additions
- Configured destination and port thresholds now apply to combined review flags.
- Generate a local interactive review table: `python -m graph_ids.dashboard` (with PYTHONPATH=src). Open `outputs/dashboard.html` in a browser; filter by text or review flags. No live monitoring.
- Endpoint-bearing CICIDS-style CSV adapter: `python -m graph_ids.benchmark --input path/to/authorized.csv --output data/normalized.csv --timezone America/Halifax --date-format "%Y-%m-%d %H:%M:%S"`. The timezone and date format are examples only; verify actual capture metadata. Requires Source IP, Destination IP, Destination Port, Protocol, Timestamp, Label, Total Length of Fwd Packets, Total Length of Bwd Packets. Endpoint-free exports are rejected. Adapter tested on fabricated fixture only; no CICIDS2017 records acquired or validated. Labels retained but not used as truth by the main CLI.
- Research includes the unchanged v0.4.0 thesis draft and v0.5.0 addendum. Combined OR metrics are retrospective on the same synthetic holdout, not independent validation.
- 19 automated tests passed locally. Browser interaction has not been manually tested.

## Milestone 6 — IoT and local assistant (v0.6.0)
Run from project root after setting PYTHONPATH=src and installing dependencies:

```powershell
python -m graph_ids.iot --question "Explain risk"
python -m graph_ids.iot --question "Summarize alerts"
python -m graph_ids.iot --question "Recommend actions"
```

The optional IoT module uses an explicit JSON inventory and configured per-device allowlists and window limits. Sample device identities are fictional assignments to existing synthetic IPs, not inferred hardware identities. Unknown devices are excluded, not declared safe. Scores are 25 points per policy violation category, not calibrated probabilities. Fan-out and volume flags are nonspecific, not botnet attribution. The assistant uses deterministic intent matching and templates, not an LLM; the existing Random Forest remains the learned AI component. No external API, live capture, automatic mitigation or real IoT validation. Outputs: `iot_review.csv` and `iot_assistant_report.txt`. Existing dashboard remains separate. Configure limits for the chosen window length.
