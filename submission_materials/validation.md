# Validation criteria applied to every archived dataset

For every output file, 30 replications (runId 1–30), 100 nodes, 101 daily steps:

| Check | Expected |
|-------|----------|
| Rows | 303000 rows (30 × 10100) |
| Per-run rows | exactly 10100 for each runId |
| Duplicates | none on (`runId`, `time`, `nodeId`) |
| `scenario` / `strategy` columns | single value matching the batch |
| Disruption onset | first `isDisrupted == true` at `time == 10` |
| Disrupted node count | 1 for A1, A1_Hub, C1_Plus; 3 for A1_Multi; 0 for C1 and C1 scans |
| Fulfilment while disrupted | 0 |
| Recovery | node-level OFR back to its pre-disruption level afterwards |
| `financialShockMultiplier` | 1.0 before day 10, shock value for 10–98, 1.0 from day 99 |
| Network OFR during shock | ≈ baseline × M (linear in the multiplier) |

Reference points observed in the smoke runs:

| Batch | Network OFR during shock |
|-------|--------------------------|
| M = 0.4 | 0.3994 |
| M = 0.8 | 0.7921 |

Network baseline (days 0–9) is 0.9720; the shock-period value scales almost exactly with M.

Validation code: `../t2/` scripts (`check_*.py`) or the consolidated `src/validate.py` in the
repository root.
