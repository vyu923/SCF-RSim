# SCF-RSim: A Closed-Loop Simulation Framework for Supply Chain Finance Resilience Assessment

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25655671.svg)](https://doi.org/10.5281/zenodo.25655671)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This repository holds the simulation model, the scenario-by-scenario model code, the
analysis scripts and the summary results behind the paper of the same title (submitted to
*Journal of Simulation*).

It accompanies the archived datasets on Zenodo (DOI: 10.5281/zenodo.25655671).

## Repository layout

| Path | Contents |
|------|----------|
| `model/` | `SCF_RSim_v2_final.alp` — AnyLogic 8.9.8 model (snapshot of 2026-11-29) |
| `model_code/` | Every piece of Java in the model, plus the six scenario disruption actions and a scenario-neutral `OnStartup` template |
| `scenarios/` | 12 self-contained scenario folders, each with 14 Java files + `CONFIG.md` |
| `submission_materials/` | Packaged supplementary material (same content + `model_configuration.md`, `experiment_settings.csv`, `validation.md`) |
| `scripts/` | Validation, metric computation, paired tests, rerouting analysis |
| `results/` | Aggregated per-replication loss/recovery CSVs for three scenarios |
| `figures/` | Rerouting evidence figures (PDF + PNG) |
| `docs/` | `data_dictionary.md` (CSV columns, file naming, sizes) |

`scenarios/` is the authoritative source for reproducing a specific scenario: the `.alp`
stores only the one `testDisruption` body it was last configured with (the C1 multiplier
scan). `CONFIG.md` in each scenario folder gives the exact settings and a three-step recipe.

## Model in brief

* 100-node Barabási–Albert network (m₀ = 5, m = 2), simulated for 100 days, 1-day steps.
* A financial shock is a global multiplier *M* applied to every node
  (`effectiveLiquidity = liquidityRatio * financialShockMultiplier`), reversible by restoring *M*.
* A physical disruption halts a node for *D* days (`isDisrupted`, `disruptedDaysLeft`).
* The rule-based intervention (SCF-RSim) raises a node's liquidity by +0.1 when its health
  score falls below 0.6 (capped at 0.8) — a fixed rule, not a learned controller.
* Metrics: resilience loss (integral of the deficit below the 95% baseline) and recovery time
  (first day back at 95% of baseline).

Scenarios: physical `A1` / `A1_Hub` / `A1_Multi`, financial `C1`, compound `C1_Plus`
(each with strategy `S0` and `SCF_RSim`), plus two sweeps: `C1_scan` (M = 0.2–0.8) and
`A1_Hub_scan` (D = 7–30 days).


## Model revision (2026-12-26)

The liquidity factor used in `SCFNode.dailyUpdate` is
`min(1, effectiveLiquidity / initial liquidity)` (previously it divided by the current
liquidity ratio, which cancels and neutralises any liquidity intervention). Under this
formulation the threshold-triggered intervention is effective: in the `C1` and `C1_Plus`
scenarios it reduces the resilience loss by 37% (34.23 → 21.52 and 34.28 → 21.58). The `C1`
and `C1_Plus` SCF datasets were regenerated; the S0 baselines and the two parameter sweeps
are unchanged.

## Reproducing a scenario

1. Open `model/SCF_RSim_v2_final.alp` in AnyLogic 8.9.8 (AlpVersion 8.9.7).
2. In the chosen `scenarios/<NAME>/` folder, paste `Main/testDisruption.java` into
   **Main → Event `testDisruption` → Action**, and follow the `On startup` and experiment
   settings in `CONFIG.md`.
3. Run 30 replications and validate the output with `python scripts/validate_<scenario>.py`.

All validation scripts expect the data files in `./data/` (relative path) or accept a
directory argument; see `scripts/README.md`.

## Data availability

The 17 datasets (≈506 MB uncompressed, 66 MB zipped) are archived with this repository as
`release/SCF-RSim_datasets_v1.0.zip` and mirrored on Zenodo (DOI: 10.5281/zenodo.25655671).
File names and columns are described in `docs/data_dictionary.md`.

## Citation

If you use this repository, please cite the Zenodo archive and the paper:

- **Zenodo archive (concept DOI, all versions):** https://doi.org/10.5281/zenodo.25655671
  (v1.0 = 10.5281/zenodo.25655672, v1.1 = 10.5281/zenodo.25655816, v1.2 = 10.5281/zenodo.25655882)
- **Paper:** Hu, W. (2026). *SCF-RSim: A Closed-Loop Simulation Framework for Supply Chain Finance
  Resilience Assessment.* Journal of Simulation (under review; manuscript ID 263408484).

Machine-readable citation metadata are in `CITATION.cff`.

## Licence

Code: MIT (`LICENSE`). Data: CC BY 4.0.
