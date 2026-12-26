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
| Output file | `C1_S0_M<shockMultiplierValue>_30runs.csv` (built in `On startup`) |
| Replications | 30 |
| Stop time / time unit | 100 / days |
| `testDisruption` | Timeout, occurs once, t = 9 days |
| `dailyRecoveryCheck` | Timeout, cyclic, 1 day, first at 0 |
| Random seed | independently generated per run (`Random seed (unique simulation runs)`) |

## Reproduce in three steps

1. In `Main/OnStartup.java`, replace `/path/to/simulation_results/` with your output
   directory; the `csvPath` line already concatenates `shockMultiplierValue` into the file name.
2. Replace the whole body of **Main → Event `testDisruption` → Action** with
   `Main/testDisruption.java`.
3. Delete any pre-existing output file, then run 30 replications with seeds 1–30.

Deleting the old file first is mandatory: `recordData()` opens the file with append = true, so a
second pass over the same file duplicates rows without warning.

## Result (30 replications)

| Metric | Value |
|--------|-------|
| Resilience loss | 69.1561 (M=0.2) · 51.4576 (±0.4487, M=0.4) · 34.2457 (±0.3216, M=0.6) · 17.0361 (±0.1646, M=0.8) |
| Recovery time | 89.0 days at every multiplier (saturates at the 90-day shock window) |

Driven by the experiment parameter shockMultiplierValue (0.2 / 0.4 / 0.6 / 0.8).

No SCF-RSim counterpart was run for this sweep: all replications use S0, and the exercise is
the sweep of `shockMultiplierValue` only.

## Validation

`python ../src/validate.py --scenario c1_scan --data <file>` asserts 303000 rows,
`runId` 1–30 with 10100 rows each, trigger day 10, zero fulfilment while disrupted, and the
recovery level afterwards — the same assertions the archived data satisfies.

## Provenance

Shared elements are extracted verbatim from `SCF_RSim_v2_final.alp`; the disruption action is
extracted verbatim from the .alp.
