# C1_SCF — complete model code (SCF_RSim)

Self-contained copy of every piece of Java needed to reproduce this run. Nothing else in the
model has to be edited, and no other folder has to be consulted.

## What is disrupted

A global liquidity multiplier M = 0.6 is applied to every node for 90 days; no physical disruption.

## Files

| File | Goes to |
|------|---------|
| `Main/OnStartup.java` | Main → On startup |
| `Main/testDisruption.java` | Main → Event `testDisruption` → Action |
| `Main/dailyRecoveryCheck.java` | Main → Event `dailyRecoveryCheck` → Action |
| `Main/connect.java` | Main → Function `connect()` |
| `SCFNode/OnStartup.java` | SCFNode → On startup |
| `SCFNode/dailyUpdate.java` | SCFNode → Event `dailyUpdate` → Action |
| `SCFNode/` (8 more) | SCFNode → the function of the same name |

## Experiment settings

| Item | Value |
|------|-------|
| `currentScenario` | `"C1"` |
| `currentStrategy` | `"SCF_RSim"` |
| Output file | `C1_SCFRSim_30runs.csv` |
| Replications | 30 |
| Stop time / time unit | 100 / days |
| `testDisruption` | Timeout, occurs once, t = 9 days |
| `dailyRecoveryCheck` | Timeout, cyclic, 1 day, first at 0 |
| Random seed | fixed, equal to `runId` (1–30) |

## Reproduce in three steps

1. In `Main/OnStartup.java`, replace `/path/to/simulation_results/` with your output
   directory. The file name `C1_SCFRSim_30runs.csv` is already filled in.
2. Replace the whole body of **Main → Event `testDisruption` → Action** with
   `Main/testDisruption.java`.
3. Delete any pre-existing output file, then run 30 replications with seeds 1–30.

Deleting the old file first is mandatory: `recordData()` opens the file with append = true, so a
second pass over the same file duplicates rows without warning.

## Result (30 replications)

| Metric | Value |
|--------|-------|
| Resilience loss | 21.5164 ± 0.8694 |
| Recovery time | 88.79 ± 0.01 days |

Recovery coincides with the end of the shock window, so the recovery metric saturates at the shock length.

The paired comparison against the S0 run gives a difference of 12.71 (t = 77.7, p = 3.3e-35, Cohen's d = 14.2):
the threshold-triggered intervention reduces the resilience loss by 37%.

## Validation

`python ../src/validate.py --scenario c1 --data <file>` asserts 303000 rows,
`runId` 1–30 with 10100 rows each, trigger day 10, zero fulfilment while disrupted, and the
recovery level afterwards — the same assertions the archived data satisfies.

## Provenance

Shared elements are extracted verbatim from `SCF_RSim_v2_final.alp`; the disruption action is
reconstructed from the run that produced the archived data.
