# Model configuration — SCF-RSim (AnyLogic 8.9.8)

Everything below was extracted from `model/SCF_RSim_v2_final.alp` (AlpVersion 8.9.7).
Element names are exactly those shown in AnyLogic's Properties panel.

## 1. Main — parameters

| Name | Type | Default value | Role |
|------|------|---------------|------|
| `currentStrategy` | String | `"S0"` | `"S0"` = no intervention; `"SCF_RSim"` = rule-based liquidity support |
| `csvPath` | String | `".../C1_test1_M0.4.csv"` | Output file; overwritten at the top of *On startup* |
| `runId` | int | `1` | Replication index (1–30), also written into every CSV row |
| `currentScenario` | String | `"C1"` | Scenario tag written into the `scenario` column |
| `MODEL_VERSION` | String | `"v1.0-final"` | Model release tag |
| `DISRUPTION_DURATION` | int | `14` | Physical disruption length for the main experiments |
| `shockMultiplierValue` | double | `0.4` | Swept by the C1 intensity scan (0.2/0.4/0.6/0.8) |
| `durationValue` | int | `14` | Swept by the A1_Hub duration scan (7/14/30) |

The default of `shockMultiplierValue` (0.4) and of `csvPath` are leftovers from the last smoke
run; every experiment overrides them. They do not affect a fresh run.

## 2. Main — plain variables

| Name | Type | Initial value | Constant | Role |
|------|------|---------------|----------|------|
| `financialShockMultiplier` | double | `1.0` | no | Global liquidity multiplier *M* |
| `shockEndTime` | double | `-1.0` | no | Day the shock ends; set by `testDisruption` |
| `DEBUG` | boolean | `false` | no | Enables per-node tracing |

All three are non-static, so every run starts from the initial value. `On startup` additionally
resets `financialShockMultiplier` and `shockEndTime` explicitly.

## 3. Main — events

| Event | Trigger | Mode | First occurrence | Recurrence | Action |
|-------|---------|------|------------------|------------|--------|
| `testDisruption` | Timeout | Occurs once | **9 days** | — | Scenario-specific disruption (see `02_scenario_folders/*/Main/testDisruption.java`) |
| `dailyRecoveryCheck` | Timeout | Cyclic | 0 days | 1 day | If `financialShockMultiplier != 1.0 && time() >= shockEndTime` → set multiplier back to 1.0 |

`testDisruption` fires at t = 9 rather than t = 10 so that the first affected daily step is
`time = 10`, which is the boundary used by every validation script.

## 4. Main — functions

| Function | Body |
|----------|------|
| `connect(SCFNode a, SCFNode b)` | Adds the two nodes to each other's neighbour lists (`upstreamList` / `downstreamList`) |

## 5. SCFNode — parameters (population)

| Name | Type | Default value |
|------|------|---------------|
| `initialHealth` | double | `uniform(0.65, 0.85)` |
| `liquidityRatio` | double | `uniform(0.3, 0.8)` |
| `debtToEquity` | double | `uniform(0.5, 2.0)` |
| `creditScore` | double | `normal(675, 85)` |
| `productionCapacity` | int | `(int) uniform(500, 2000)` |
| `inventory` | double | `uniform(200, 800)` |
| `theta` | double | `uniform(0.3, 0.7)` |
| `isDisrupted` | boolean | `false` |
| `disruptedDaysLeft` | int | `0` |

Every parameter is drawn from the model's random stream, so the topology and the parameter
draws are both governed by the run seed.

## 6. SCFNode — variables and collections

| Name | Type | Initial | Role |
|------|------|---------|------|
| `healthScore` | double | 0 | Composite score, recomputed in `getHealthScore()` |
| `orderFulfillmentRate` | double | 0 | Fulfilment ratio of the last step; 0 while disrupted |
| `totalDemand` | double | 0 | Demand collected from downstream this step |
| `incomingShipments` | double | 0 | Received units accumulator |
| `normalLiquidityRatio` | double | 0 | Baseline liquidity saved at t = 0 |
| `upstreamList` | Collection | empty | Suppliers |
| `downstreamList` | Collection | empty | Customers |

## 7. SCFNode — events

| Event | Trigger | Mode | First occurrence | Recurrence | Action |
|-------|---------|------|------------------|------------|--------|
| `dailyUpdate` | Timeout | Cyclic | 0 days | 1 day | 8 steps: disruption handling → demand → orders → production → fulfilment (liquidity-coupled) → intervention → log → `recordData()` |

## 8. SCFNode — functions

| Function | What it does |
|----------|--------------|
| `getEffectiveLiquidity()` | `liquidityRatio * main.financialShockMultiplier` |
| `getHealthScore()` | `0.4*OFR + 0.3*min(1, inventory/1000) + 0.3*effectiveLiquidity` |
| `updateHealthScore()` | Stores the score returned by `getHealthScore()` |
| `recordData()` | Appends one CSV row per node per day |
| `degree()` | `upstreamList.size() + downstreamList.size()` |
| `receiveOrder(q)` | Adds `q` to `totalDemand` |
| `getOrderQuantity()` | Returns the order quantity for the step |
| `receiveShipment(q)` | Adds a delivered quantity to `incomingShipments` |

## 9. CSV columns (one row per node per day)

| # | Column | Source |
|---|--------|--------|
| 1 | `runId` | `main.runId` |
| 2 | `scenario` | `main.currentScenario` |
| 3 | `strategy` | `main.currentStrategy` |
| 4 | `time` | `getTime()` |
| 5 | `nodeId` | `getName()` |
| 6 | `healthScore` | `getHealthScore()` |
| 7 | `orderFulfillmentRate` | node state |
| 8 | `isDisrupted` | node state |
| 9 | `liquidityRatio` | node state |
| 10 | `effectiveLiquidity` | `getEffectiveLiquidity()` |
| 11 | `financialShockMultiplier` | `main.financialShockMultiplier` |
| 12 | `degree` | `degree()` |

## 10. Two mechanisms worth keeping in mind when reading the code

**Financial shock is multiplicative and fully reversible.**

```
effectiveLiquidity = liquidityRatio * financialShockMultiplier
liquidityFactor   = effectiveLiquidity / liquidityRatio      (= M during a shock)
actualToShip      = toShip * liquidityFactor
```

Restoring `financialShockMultiplier` to 1.0 therefore restores the exact pre-shock state,
including any intervention applied before the shock.

**Intervention is a fixed rule, not a controller.**

```
if (currentStrategy == "SCF_RSim" && !isDisrupted && healthScore < 0.6)
    liquidityRatio = min(0.8, liquidityRatio + 0.1)
```

Threshold 0.6, increment 0.1, cap 0.8, no learning, no history dependence.
