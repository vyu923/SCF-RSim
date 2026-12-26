# Scenario folders

Twelve self-contained folders. Each holds **every piece of Java** the run needs — 14 files —
so a single folder is enough to rebuild one run without consulting any other folder.

```
scenarios/A1_S0/
├── CONFIG.md                  settings, result, three-step reproduction, validation
├── Main/OnStartup.java        batch path + identifiers, BA network, CSV header
├── Main/testDisruption.java   the scenario action
├── Main/dailyRecoveryCheck.java
├── Main/connect.java
└── SCFNode/                   10 files: On startup, dailyUpdate, 8 functions
```

Only `Main/OnStartup.java` and `Main/testDisruption.java` differ between folders. The other
twelve files are byte-identical everywhere; they are duplicated on purpose.

| Folder | Disruption | Strategy | Archived data | Loss | Recovery (d) |
|--------|-----------|----------|---------------|------|--------------|
| [A1_S0](A1_S0/CONFIG.md) | first production node, 14 d | S0 | `A1_S0_30runs.csv` | 0.0000 | 0.0 |
| [A1_SCF](A1_SCF/CONFIG.md) | same | SCF-RSim | `A1_SCFRSim_30runs.csv` | 0.0000 | 0.0 |
| [A1_Hub_S0](A1_Hub_S0/CONFIG.md) | highest-degree node, 14 d | S0 | `A1_Hub_S0_30runs.csv` | 0.0000 | 0.0 |
| [A1_Hub_SCF](A1_Hub_SCF/CONFIG.md) | same | SCF-RSim | `A1_Hub_SCFRSim_30runs.csv` | 0.0000 | 0.0 |
| [A1_Multi_S0](A1_Multi_S0/CONFIG.md) | three highest-degree nodes, 14 d | S0 | `A1_Multi_S0_30runs.csv` | 0.0000 | 0.0 |
| [A1_Multi_SCF](A1_Multi_SCF/CONFIG.md) | same | SCF-RSim | `A1_Multi_SCFRSim_30runs.csv` | 0.0000 | 0.0 |
| [C1_S0](C1_S0/CONFIG.md) | — (M = 0.6, 90 d) | S0 | `C1_S0_30runs.csv` | 34.2262 | 88.8 |
| [C1_SCF](C1_SCF/CONFIG.md) | same | SCF-RSim | `C1_SCFRSim_30runs.csv` | 34.2262 | 88.8 |
| [C1_Plus_S0](C1_Plus_S0/CONFIG.md) | highest-degree node, 14 d | S0 | `C1_Plus_S0_30runs.csv` | 34.2844 | 88.8 |
| [C1_Plus_SCF](C1_Plus_SCF/CONFIG.md) | same | SCF-RSim | `C1_Plus_SCFRSim_30runs.csv` | 34.2844 | 88.8 |
| [C1_scan](C1_scan/CONFIG.md) | — (M swept 0.2–0.8) | S0 | `C1_S0_M{0.2,0.4,0.6,0.8}_30runs.csv` | increasing in M | ≈ 88.8 |
| [A1_Hub_scan](A1_Hub_scan/CONFIG.md) | highest-degree node, *D* days | S0 | `A1_Hub_S0_D{7,14,30}_30runs.csv` | 0.0000 (expected) | 0.0 |

Each strategy pair uses identical seeds and identical disruption settings; the paired
difference is what the paper reports, and in every scenario it is exactly zero.

## Prefer one build for all scenarios?

`../model_code/Main/OnStartup_generalized.java` derives the archive file name from
`currentScenario`, `currentStrategy` and the sweep parameters, so a single model build serves
every folder above. It is a template, not extracted code.

## Two model snapshots survive

AnyLogic keeps no revision history, so the intermediate states used between June and November
are unrecoverable. Two snapshots bracket the work:

| Snapshot | Date | Contents |
|----------|------|----------|
| `SCF_RSim/SCF_RSim.alp` | 2026-06-14 | earliest working model: A1 only, `disruptedDaysLeft = 14` hard-coded, 7 Main variables, no scenario variable |
| `SCF_RSim_v2_final/SCF_RSim_v2_final.alp` | 2026-11-29 | final: parameterised scenarios and sweeps, 12 Main variables |

Programmatic diff of the two snapshots:

* **Main variables added** — `DISRUPTION_DURATION`, `shockMultiplierValue`, `durationValue`,
  `MODEL_VERSION`; **SCFNode variable added** — `normalLiquidityRatio`.
* **`testDisruption`** — an A1-only body with a hard-coded 14-day halt became the C1 multiplier
  scan driven by `shockMultiplierValue`.
* **`Main/OnStartup`** — gained three batch assignments and two reset lines; the network
  construction is unchanged apart from comments and one log string.
* **`SCFNode/OnStartup`** — shrank from 1841 to 186 characters. In the June snapshot the daily
  operating loop had also been pasted into *On startup*, so each agent executed one extra
  operating step at t = 0. The final snapshot keeps only `normalLiquidityRatio = liquidityRatio;`.

That June behaviour is recorded here rather than corrected: the June experiments
(`simulation_results/`) are provenance, not part of the archived result set, and the twelve
folders above are reproducible from `SCF_RSim_v2_final.alp` plus the disruption action in the
matching folder. The `.alp` stores only the action it was last configured with (the C1 multiplier
scan); every other scenario pastes its own `Main/testDisruption.java` — no other edit is needed.
