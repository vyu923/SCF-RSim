# Scripts

All scripts were used to validate the datasets and to produce the numbers in the paper.
They read CSV files from `./data/` (create it and drop the downloaded CSVs there) and write
figures to `./figures/`.

| Script | Purpose |
|--------|---------|
| `validate_A1_S0.py` | Integrity checks for A1+S0 (rows, runId, disruption logic, trend) |
| `validate_A1_Hub_S0.py`, `validate_A1_Hub_SCFRSim.py` | Same for the hub-node pair |
| `validate_A1_Multi_S0.py`, `validate_A1_Multi_SCFRSim.py` | Same for the three-node pair |
| `validate_C1_Plus_S0.py`, `validate_C1_Plus_SCFRSim.py` | Same for the compound scenario |
| `validate_C1_SCFRSim.py` | Same for C1+SCF-RSim |
| `validate_c1_scan.py` | Integrity + metrics for the four C1 sweep files |
| `validate_duration_scan.py` | Same for the three duration sweep files |
| `analyze_all_experiments.py` | Resilience loss and recovery time for the 10 main datasets |
| `compare_A1_S0_vs_SCF.py` | Paired comparison A1+S0 vs A1+SCF-RSim |
| `analyze_hub_comparison.py` | A1 / A1_Hub / S0 / SCF comparison table |
| `analyze_c1_pairwise.py` | Paired tests for C1 and C1_Plus |
| `rerouting_figures.py` | Node-vs-network OFR curves (Fig. 1/2) |
| `rerouting_evidence.py` | Rerouting evidence + boxplot for A1 / A1_Hub / A1_Multi |

Run from the repository root, e.g.:

```bash
mkdir -p data && cp /path/to/CSVs/*.csv data/
python scripts/validate_A1_Hub_S0.py
```
