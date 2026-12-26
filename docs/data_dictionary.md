# Data dictionary

## Revision note (2026-12-26)

The liquidity factor in `SCFNode.dailyUpdate` was corrected to
`min(1, effectiveLiquidity / initial liquidity)` so that the threshold-triggered intervention can
affect fulfilment (previously the intrinsic liquidity ratio cancelled out). `C1_SCFRSim_30runs.csv`
and `C1_Plus_SCFRSim_30runs.csv` were regenerated with the corrected model: resilience loss
21.5164 ± 0.8694 and 21.5765 ± 0.8715, recovery 88.79 days. All S0 datasets and both sweeps are
unchanged, because their liquidity factor is identical under the two formulations.

Seventeen CSV datasets, 30 replications each, produced by `model/SCF_RSim_v2_final.alp`.
Total size ≈ 506 MB (stored on Zenodo, not in this repository).

## Files

| File | Scenario | Strategy | Multiplier M | Disruption D (d) |
|------|----------|----------|-------------|------------------|
| `A1_S0_30runs.csv` | A1 | S0 | — | 14 (first maker) |
| `A1_SCFRSim_30runs.csv` | A1 | SCF_RSim | — | 14 |
| `A1_Hub_S0_30runs.csv` | A1_Hub | S0 | — | 14 |
| `A1_Hub_SCFRSim_30runs.csv` | A1_Hub | SCF_RSim | — | 14 |
| `A1_Multi_S0_30runs.csv` | A1_Multi | S0 | — | 14 |
| `A1_Multi_SCFRSim_30runs.csv` | A1_Multi | SCF_RSim | — | 14 |
| `C1_S0_30runs.csv` | C1 | S0 | 0.6 | — |
| `C1_SCFRSim_30runs.csv` | C1 | SCF_RSim | 0.6 | — |
| `C1_Plus_S0_30runs.csv` | C1_Plus | S0 | 0.6 | 14 (hub) |
| `C1_Plus_SCFRSim_30runs.csv` | C1_Plus | SCF_RSim | 0.6 | 14 |
| `C1_S0_M0.2_30runs.csv` … `C1_S0_M0.8_30runs.csv` (4 files) | C1 (sweep) | S0 | 0.2 / 0.4 / 0.6 / 0.8 | — |
| `A1_Hub_S0_D7/D14/D30_30runs.csv` (3 files) | A1_Hub (sweep) | S0 | — | 7 / 14 / 30 (hub) |

Note: `C1_S0_M0.6_30runs.csv` is the parameterised re-run of the C1 baseline; the main
`C1_S0_30runs.csv` uses the original code path. Both agree in loss (34.25 vs 34.23).

## Columns (12)

| # | Column | Meaning |
|---|--------|---------|
| 1 | `runId` | Replication index 1–30 |
| 2 | `scenario` | `A1`, `A1_Hub`, `A1_Multi`, `C1`, `C1_Plus` |
| 3 | `strategy` | `S0` or `SCF_RSim` |
| 4 | `time` | Simulation day 0–100 |
| 5 | `nodeId` | Agent name, e.g. `SCFNode[4]` |
| 6 | `healthScore` | 0.4·OFR + 0.3·min(1, inventory/1000) + 0.3·effectiveLiquidity |
| 7 | `orderFulfillmentRate` | 0–1, the operational performance of the node |
| 8 | `isDisrupted` | true while a physical disruption is in effect |
| 9 | `liquidityRatio` | Intrinsic liquidity state |
| 10 | `effectiveLiquidity` | `liquidityRatio × financialShockMultiplier` |
| 11 | `financialShockMultiplier` | Global multiplier M (1.0 outside the shock window) |
| 12 | `degree` | Upstream + downstream neighbours |

## Shape of a file

30 runIds × 101 days × 100 nodes = **303,000 data rows** (+1 header). Rows within a runId
are ordered by `time`, nodes within a day by name.

Disruption timing: `testDisruption` fires at t = 9, so the first affected day is
`time = 10`; the recorded disrupted span is D−1 days (the countdown begins on day 10) and
the node recovers one day after the last disrupted one.

Random seeds: the 10 main datasets use fixed seeds equal to `runId`; the two sweeps use
independently drawn seeds because the parameter-variation experiment in this AnyLogic version
has no per-run seed expression.
