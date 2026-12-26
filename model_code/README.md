# Model code — SCF-RSim (AnyLogic 8.9.8)

This folder holds every piece of Java that lives inside the AnyLogic model, so that the
model can be rebuilt from source rather than only archived as a binary `.alp`.

Model file: `../model/SCF_RSim_v2_final.alp` (AnyLogic 8.9.8, AlpVersion 8.9.7).

## 1. Shared code (extracted verbatim from the .alp)

| File | AnyLogic element |
|------|------------------|
| `Main/OnStartup.java` | Main → On startup |
| `Main/connect.java` | Main → Function `connect()` |
| `Main/dailyRecoveryCheck.java` | Main → Event `dailyRecoveryCheck` → Action |
| `SCFNode/OnStartup.java` | SCFNode → On startup |
| `SCFNode/dailyUpdate.java` | SCFNode → Event `dailyUpdate` → Action |
| `SCFNode/getEffectiveLiquidity.java` | SCFNode → Function |
| `SCFNode/getHealthScore.java` | SCFNode → Function |
| `SCFNode/updateHealthScore.java` | SCFNode → Function |
| `SCFNode/recordData.java` | SCFNode → Function |
| `SCFNode/degree.java` | SCFNode → Function |
| `SCFNode/receiveOrder.java` | SCFNode → Function |
| `SCFNode/getOrderQuantity.java` | SCFNode → Function |
| `SCFNode/receiveShipment.java` | SCFNode → Function |

`Main/testDisruption.java` is the **last configured** version (the C1 multiplier scan).
The per-scenario variants are in `disruption_actions/`.

## 2. Mechanical core

Two mechanisms drive every result:

**Financial shock — global multiplier**

```
effectiveLiquidity = liquidityRatio * financialShockMultiplier        (SCFNode.getEffectiveLiquidity)
actualToShip       = toShip * (effectiveLiquidity / liquidityRatio)   (SCFNode.dailyUpdate, step 5)
```

`financialShockMultiplier` is a Main variable; it is set to 0.6 (or the scanned value) by
`testDisruption`, and reset to 1.0 by `dailyRecoveryCheck` once `time() >= shockEndTime`.
Because the shock and the intrinsic liquidity state are separate, the shock is fully
reversible: restoring the multiplier does not disturb any intervention already applied.

**Rule-based intervention**

```
if (currentStrategy == "SCF_RSim" && !isDisrupted && healthScore < 0.6)
    liquidityRatio = min(0.8, liquidityRatio + 0.1)
```

Fixed threshold, fixed increment, no learning. It reads the state every day and acts on it —
a closed feedback loop in the information sense, not an adaptive controller.

## 3. Scenario → disruption action → experiment settings

`testDisruption` fires once at **t = 9 days** (one day before the first affected step), which
makes the disturbance visible from `time = 10` in the recorded data.

| Scenario | Action file | Physical disruption | Financial shock | Main variables set |
|----------|-------------|--------------------|-----------------|--------------------|
| A1 | `A1_single_manufacturer.java` | first node with `productionCapacity > 0`, 14 d | — | `currentScenario="A1"` |
| A1_Hub | `A1_Hub_highest_degree.java` | highest-degree node, 14 d | — | `currentScenario="A1_Hub"` |
| A1_Multi | `A1_Multi_three_nodes.java` | three highest-degree nodes, 14 d | — | `currentScenario="A1_Multi"` |
| C1 | `C1_financial_shock.java` | — | M = 0.6, 90 d | `currentScenario="C1"` |
| C1_Plus | `C1_Plus_compound.java` | highest-degree node, 14 d | M = 0.6, 90 d | `currentScenario="C1_Plus"` |
| C1 scan | `Main/testDisruption.java` | — | M = `shockMultiplierValue`, 90 d | `currentScenario="C1"` |
| A1_Hub duration scan | `scan_A1_Hub_duration.java` | highest-degree node, `durationValue` d | — | `currentScenario="A1_Hub"` |

Strategy is selected by `currentStrategy` (`"S0"` or `"SCF_RSim"`).

## 4. Provenance of the code in this folder

- `Main/*` and `SCFNode/*` — extracted programmatically from the shipped `.alp`; identical to
  what produced the archived datasets.
- `disruption_actions/*` — `C1` scan and the general structure are extracted; the six
  historical variants were overwritten in the model as the experiment progressed and are
  reconstructed from the runs that generated the archived data. Each reconstruction is
  consistent with the recorded data: the validation scripts in `../src/` assert the number of
  disrupted nodes (1 for A1 / A1_Hub / C1_Plus, 3 for A1_Multi), the trigger day (10), the
  zero fulfilment rate during disruption, and the recovery level afterwards. Any file whose
  output does not satisfy those assertions would be caught immediately.

## 5. Assembling the model

1. Open `../model/SCF_RSim_v2_final.alp` in AnyLogic 8.9.8.
2. Paste the shared code into the elements listed in §1 (they are already there in the
   shipped model; this list is for rebuilding from scratch).
3. For the scenario you want, paste the corresponding file from `disruption_actions/` into
   **Main → Event `testDisruption` → Action**.
4. Set `currentScenario`, `currentStrategy`, and for scans the range parameters
   (`shockMultiplierValue`, `durationValue`) in the experiment.
5. Set `csvPath` — see §6.

## 6. Caveats that matter for reproduction

**`csvPath` is configured per batch.** The shipped `OnStartup` contains the path used for the
last C1 scan batch (`.../C1_S0_M<value>_30runs.csv`) together with `currentStrategy="S0"` and
`currentScenario="C1"`. For other scenarios these three lines must be changed, or moved into
the experiment's parameter table. This is why the archived data lives in scenario-named files.

**Data rows are appended, never overwritten.** `recordData()` opens the file with
`append = true` and `OnStartup` writes the header only when the file does not yet exist.
Running the same `runId` twice therefore duplicates rows silently — always delete the target
file before a batch, and check row counts afterwards (`303000` rows for 30 replications).

**Random seeds.** Replications of the archived main experiments used fixed seeds equal to
`runId` (set in the `Simulation` experiment). The multiplier-scan batch used independently
generated seeds, because the parameter-variation experiment in this AnyLogic version offers
no per-run seed expression and `Engine.setRandomSeed` is not available.

**Leftover elements.** The model still carries a few unused elements from earlier iterations
(a duplicate SCFNode parameter `amount`, and Main parameters `a`, `b`, `initialHealth`).
They are inert; they are kept so that the shipped `.alp` stays byte-identical to the model
that produced the data.
