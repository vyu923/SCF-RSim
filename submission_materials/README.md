# Submission materials — SCF-RSim

Everything an editor, a reviewer or a replicator needs, packaged for upload as
supplementary material.

| Folder / file | Contents | Suggested upload category |
|---------------|----------|---------------------------|
| `00_model/SCF_RSim_v2_final.alp` | AnyLogic 8.9.8 model (62 KB) | Model / Software |
| `01_model_code/` | All 14 Java elements + generic OnStartup template | Supplementary (code) |
| `02_scenario_folders/` | 12 self-contained scenario folders (14 java + CONFIG.md each) | Supplementary (code) |
| `model_configuration.md` | Parameters, variables, events, functions, CSV dictionary | Supplementary (document) |
| `experiment_settings.csv` | The 12 scenario settings in one table | Supplementary (table) |
| `validation.md` | Checks applied to every archived dataset | Supplementary (document) |

## Suggested reading order for a reviewer

1. `model_configuration.md` — what the model contains, 10 minutes.
2. `02_scenario_folders/<scenario>/CONFIG.md` — the one scenario they want to inspect.
3. `01_model_code/README.md` — the mechanics (shock, intervention, closed loop).

## Three points the code makes explicit

* The financial shock is a **multiplier**, not a permanent modification: reversible by
  construction.
* The intervention is a **fixed rule** (threshold 0.6, increment 0.1, cap 0.8), applied daily
  from the monitored state — a closed information loop, not a learning controller.
* `recordData()` **appends**; a batch must start from an absent output file or the rows double.

## Reproduce one run

`02_scenario_folders/<scenario>/CONFIG.md` gives the three steps: set the path in
`Main/OnStartup.java`, paste `Main/testDisruption.java`, run 30 replications with seeds 1–30.
