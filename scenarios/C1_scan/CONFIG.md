# C1_scan — complete model code (S0)

Self-contained copy of every piece of Java needed to reproduce this run. Nothing else in the
model has to be edited, and no other folder has to be consulted.

## What is disrupted

Driven by the experiment parameter shockMultiplierValue (0.2 / 0.4 / 0.6 / 0.8).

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
| `currentStrategy` | `"S0"` |
| Output file | `C1_S0_M" + shockMultiplierValue + "_30runs.csv` |
| Replications | 30 |
| Stop time / time unit | 100 / days |
| `testDisruption` | Timeout, occurs once, t = 9 days |
| `dailyRecoveryCheck` | Timeout, cyclic, 1 day, first at 0 |
| Random seed | fixed, equal to `runId` (1–30) |

## Reproduce in three steps

1. In `Main/OnStartup.java`, replace `/path/to/simulation_results/` with your output
   directory. The file name `C1_S0_M" + shockMultiplierValue + "_30runs.csv` is already filled in.
2. Replace the whole body of **Main → Event `testDisruption` → Action** with
   `Main/testDisruption.java`.
3. Delete any pre-existing output file, then run 30 replications with seeds 1–30.

Deleting the old file first is mandatory: `recordData()` opens the file with append = true, so a
second pass over the same file duplicates rows without warning.

## Result (30 replications)

| Metric | Value |
|--------|-------|
| Resilience loss | increasing in M |
| Recovery time | ≈ 88.8 at every multiplier days |

Driven by the experiment parameter shockMultiplierValue (0.2 / 0.4 / 0.6 / 0.8).

The paired comparison against the SCF-RSim run gives a difference of exactly zero:
the intervention never changes the outcome in this scenario.

## Validation

`python ../src/validate.py --scenario c1_scan --data <file>` asserts 303000 rows,
`runId` 1–30 with 10100 rows each, trigger day 10, zero fulfilment while disrupted, and the
recovery level afterwards — the same assertions the archived data satisfies.

## Provenance

Shared elements are extracted verbatim from `SCF_RSim_v2_final.alp`; the disruption action is
extracted verbatim from the .alp.
