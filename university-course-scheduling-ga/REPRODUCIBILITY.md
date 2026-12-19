# Reproducibility guide

This document explains how to regenerate the numerical results and figures from the COMP338 project report, including the 10-course appendix. The original GA, hill-climbing, constraint, fitness, dataset and interface modules have been preserved without modifications.

## 1. Environment

The full suite was run successfully using CPython 3.13.5, Matplotlib 3.10.8, and Linux (x86_64). The original report does not specify its exact Python or plotting-library versions; the versions here describe the independently verified environment, not the original submission environment.

```bash
python -m venv .venv
# Activate the environment (see README for OS-specific commands).
python -m pip install -r requirements.txt
```

For the exact dependency versions observed during verification, install `requirements-lock.txt` instead. That snapshot may require a compatible platform/Python version. Matplotlib uses the non-interactive Agg backend, so no graphical display is needed for reproduction. Tkinter is only needed for `menu.py`.

## 2. Reproduce and verify

From the repository root:

```bash
python -m unittest discover -s tests -v
python reproduce.py --verify
```

To regenerate individual sections or change the destination:

```bash
python reproduce.py --section final --verify
python reproduce.py --section experiments --verify
python reproduce.py --section appendix --verify
python reproduce.py --output-dir output/my-run --verify
```

`--verify` compares CSV rows (excluding `Runtime(s)`) and the final summary JSON against committed reference files. A mismatch produces a nonzero exit status and lists the affected files. The comparison checks the complete final timetable as well as the reported fitness, hard/soft counts, generations and, where available, fitness evaluation counts. It does not compare PNGs pixel-for-pixel, wall-clock time, or unrecorded historical per-generation data. Seeds are set explicitly; reproducibility on other Python versions is not guaranteed.

Outputs:

```text
output/reproduced/
├── environment.json           # Observed Python, OS and Matplotlib versions
├── final/
│   ├── config.json
│   ├── summary.json
│   ├── timetable.csv
│   ├── fitness_history.csv    # Includes cumulative fitness evaluations
│   └── main_convergence.png
├── experiments/               # Six CSV tables and ten PNG figures
└── appendix/                  # Four CSV tables and six PNG figures
```

Original results are protected in `results/reference/`. The interactive menus and `python experiments.py` write to `output/` and may overwrite previous generated runs there.

## 3. Final timetable (report Section 6)

| Parameter | Value |
| :--- | :--- |
| Courses | First 20 in `data.py` |
| Seed | 42 |
| Population size | 100 |
| Generation cap | 500 |
| Selection | Tournament, k = 4 |
| Crossover | Two-point, 0.80 |
| Mutation | Random-reassignment, 0.05 per gene |
| Elitism fraction | 0.05 |
| Hard / soft weights | 100 / 10 |
| No-improvement limit | 50 |
| Acceptable soft count | 5 |

Expected: H = 0, S = 5, penalty = 50, fitness = 0.01961 (rounded), 67 generations, termination `acceptable_solution_found`.

## 4. Main experiments (report Section 5)

All experiments reset the seed to 1 for each configuration. Base size is 20 courses (except the scaling experiment). The GA generation cap is 150, no-improvement limit 120, and acceptable soft count 0. Other settings match the final-run defaults unless explicitly changed.

| Experiment | Values / strategies | Reference table |
| :--- | :--- | :--- |
| Population size | 20, 50, 100, 200 | `exp1_population_size.csv` |
| Mutation rate | 0.01, 0.05, 0.10, 0.20 | `exp2_mutation_rate.csv` |
| Crossover rate | 0.60, 0.80, 0.90 | `exp3_crossover_rate.csv` |
| Dataset size | 10, 20, 30, 40, 50 | `exp4_dataset_size.csv` |
| Advanced A | Tournament vs. roulette-wheel | `exp5_strategy_comparison.csv` |
| Advanced B | One-point vs. two-point | `exp5_strategy_comparison.csv` |
| Advanced C | Random-reassignment vs. swap | `exp5_strategy_comparison.csv` |
| Advanced D | GA vs. hill climbing | `exp6_ga_vs_hillclimbing.csv` |

Hill climbing uses five restarts, 15 sampled neighbors per step, a maximum of 2,250 iterations divided among the restarts, and the same seed and fitness weights as the GA. It stops a restart early if no sampled neighbor improves the current solution. The actual evaluation counts are 14,500 for GA and 1,145 for hill climbing. The two convergence plots use algorithm-specific iteration units and cumulative fitness evaluations, respectively.

## 5. Appendix A: 10-course sweep

Use the same experimental settings, but select the first ten courses and repeat experiments 1–3 and advanced A/B/C only. The scaling and hill-climbing experiments are not part of the appendix sweep. All 17 tested configurations reached perfect fitness (H = S = 0). Expected generation counts are in the appendix CSVs, transcribed from report Tables 13–16.

## 6. Verification record

In the preparation environment, seven unit/regression tests passed and the full reproduction command matched all 12 reference files (11 CSV files and one JSON summary), excluding runtime. The final timetable matched all 20 report rows. The console menu exit path and graphical menu startup (with a virtual display) were also tested; the full range of interactive GUI operations was not tested. GitHub Actions is configured but has not yet been executed on GitHub.

## 7. Interpretation and limitations

The source report and supplied result CSVs record different wall-clock times, while their quality metrics agree. The repository preserves those original CSVs and does not treat timing as a deterministic result. Do not infer statistical significance from the single-seed comparisons. A rigorous follow-up would use multiple independent seeds, report distributions and uncertainty, and compare algorithms under matched evaluation budgets.
