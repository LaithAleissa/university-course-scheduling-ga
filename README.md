# University Course Scheduling with a Genetic Algorithm

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-3.10.8-11557C)](https://matplotlib.org/)
[![Course](https://img.shields.io/badge/COMP338-Artificial%20Intelligence-555)](docs/project-report.pdf)

A constraint-based university timetabling system that implements a genetic algorithm (GA) from scratch in Python. It assigns courses to rooms and weekly time slots, respects mandatory scheduling constraints, and minimizes timetable preference violations. A hill-climbing baseline and a controlled set of experiments are included to evaluate the search behavior.

**Author:** Laith Al-Issa · **Course:** Artificial Intelligence (COMP338) · Birzeit University, 2025/2026

[Project report (PDF)](docs/project-report.pdf) · [Reproduction guide](REPRODUCIBILITY.md) · [Reference results](results/README.md)

## Results at a glance

The final 20-course timetable (seed 42) achieved the following result:

| Metric | Value |
| :--- | ---: |
| Courses scheduled | 20 / 20 |
| Hard constraint violations | **0** |
| Soft constraint violations | 5 |
| Best fitness | 0.01961 |
| Penalty | 50 |
| Generations | 67 |

![Fitness convergence for the final 20-course timetable](results/reference/final/main_convergence.png)

The run stopped when it reached the configured acceptable-solution criterion. The remaining violations are three early classes and two instructor preferences. See the [complete timetable](results/reference/final/timetable.csv) and [summary metrics](results/reference/final/summary.json).

## Features

- Genetic algorithm implemented using Python's standard library, with tournament and roulette-wheel selection, one- and two-point crossover, random-reassignment and swap mutation, and elitism.
- Six hard constraints and five soft constraints, combined through a weighted fitness function.
- Built-in dataset of 50 courses, 10 instructors, 6 rooms and 3 student groups, with 20 weekly time slots.
- Interactive console and Tkinter graphical interfaces.
- Four parameter/scaling experiments, three operator comparisons, and a hill-climbing baseline.
- CSV exports, fitness-convergence plots, seeded reproduction scripts, and automated tests.

## Quick start

The project has been verified with Python **3.13.5** and Matplotlib **3.10.8** on Linux. No external datasets, API keys or services are needed.

Clone the repository after it has been published (or extract the provided ZIP and open the extracted directory):

```bash
git clone https://github.com/LaithAleissa/university-course-scheduling-ga.git
cd university-course-scheduling-ga
```

Create an isolated environment:

```bash
python -m venv .venv
```

Activate it using the command appropriate for your operating system:

```bash
# macOS / Linux
source .venv/bin/activate
```

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

If your system uses `python3` or `py` instead of `python`, use that command when creating the environment.

### Console interface

```bash
python main.py
```

Choose a single GA run, the full experiment suite, an individual experiment, or exit. For the report's final timetable, select option `1` and accept the default configuration.

### Graphical interface

```bash
python menu.py
```

Tkinter must be available in your Python installation, and a graphical desktop is required. On Debian/Ubuntu, install the OS-provided `python3-tk` package if Tkinter is missing (use a matching package for your Python version). You can check Tkinter with `python -m tkinter`. The console and reproduction script do not need a display.

### Reproduce all experiments

```bash
python reproduce.py --verify
```

This non-interactive command regenerates the final timetable, all main experiments and the 10-course appendix, and checks their deterministic metrics against the committed references. Outputs are written under `output/reproduced/` and do not overwrite original results. Runtime and pixel-level plot equality are not checked.

```bash
python reproduce.py --section final --verify
python reproduce.py --section experiments --verify
python reproduce.py --section appendix --verify
```

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for exact seeds, parameters and provenance.

## Problem formulation

Each course has a fixed instructor, enrollment, room type and group membership. The algorithm searches for a room, day and period for every course. The weekly timetable covers Sunday to Thursday, with periods starting at 08:00, 09:00, 10:00 and 11:00. Rooms have capacities of 25–50 students.

### Constraints

| Hard constraints (H1–H6) | Soft constraints (S1–S5) |
| :--- | :--- |
| Instructor conflict | Avoid 08:00 classes |
| Room conflict | Avoid 11:00 classes |
| Student-group conflict | Minimize idle periods for student groups |
| Room capacity | Respect instructor time preferences |
| Room type (lecture or lab) | Limit each group's attendance to four days |
| Instructor availability | |

### Genetic algorithm

A chromosome contains one gene `(day_idx, time_idx, room_id)` for each course in fixed dataset order. The instructor is not evolved, because it is already assigned in the dataset.

```mermaid
flowchart TD
    A[Random initial population] --> B[Evaluate fitness]
    B --> C[Retain elites]
    C --> D[Select parents]
    D --> E[Crossover and mutation]
    E --> F[Evaluate offspring and form next population]
    F --> G{Stopping criterion met?}
    G -- No --> C
    G -- Yes --> H[Return best timetable]
```

With `H` hard violations and `S` soft violations, the default scoring function is:

$$P = 100H + 10S$$

$$f = \frac{1}{1+P}$$

Higher fitness is better; fitness 1.0 means no violations. A hard violation is weighted ten times more heavily than a soft violation, but the weighted score is not a mathematical guarantee of feasibility. A valid timetable requires `H = 0`.

| Final-run setting | Value |
| :--- | :--- |
| Population | 100 |
| Generation cap | 500 |
| Selection | Tournament (size 4) |
| Crossover | Two-point, probability 0.80 |
| Mutation | Random-reassignment, probability 0.05 per gene |
| Elitism | 5% |
| Acceptable soft violations | 5 (with zero hard violations) |
| No-improvement limit | 50 generations |
| Seed | 42 |

## Experimental results

The main parameter and operator comparisons use 20 courses, seed 1 and a cap of 150 generations, with the acceptable soft threshold set to zero and a no-improvement limit of 120. The 10-course appendix illustrates why a larger baseline is useful: every tested configuration in that appendix reaches perfect fitness.

### Dataset scaling

| Courses | Best fitness | Hard violations | Soft violations | Generations |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 1.00000 | 0 | 0 | 18 |
| 20 | 0.03226 | 0 | 3 | 150 |
| 30 | 0.00901 | 0 | 11 | 150 |
| 40 | 0.00383 | 0 | 26 | 150 |
| 50 | 0.00200 | 0 | 50 | 150 |

![Dataset-size convergence with a logarithmic fitness axis](results/reference/experiments/exp4_convergence_log.png)

The GA removed hard conflicts in all five reported scaling runs, while more soft violations remained as the dataset grew under a fixed generation cap.

### Parameter and operator comparisons

| Experiment | Best setting(s) in the reported run | Soft violations | Full results |
| :--- | :--- | ---: | :--- |
| Population size | 50 and 200 | 2 | [CSV](results/reference/experiments/exp1_population_size.csv) |
| Mutation rate | 1% | 2 | [CSV](results/reference/experiments/exp2_mutation_rate.csv) |
| Crossover rate | 60% | 2 | [CSV](results/reference/experiments/exp3_crossover_rate.csv) |
| Selection | Roulette-wheel | 2 | [CSV](results/reference/experiments/exp5_strategy_comparison.csv) |
| Crossover | One-point | 2 | [CSV](results/reference/experiments/exp5_strategy_comparison.csv) |
| Mutation | Random-reassignment | 3 | [CSV](results/reference/experiments/exp5_strategy_comparison.csv) |

All GA settings listed in these 20-course experiments reached zero hard violations. These are single-seed observations, not universally optimal hyperparameters.

### Genetic algorithm vs. hill climbing

| Algorithm | Fitness | Hard violations | Soft violations | Fitness evaluations |
| :--- | ---: | ---: | ---: | ---: |
| Genetic algorithm | 0.03226 | 0 | 3 | 14,500 |
| Hill climbing | 0.00175 | 4 | 17 | 1,145 |

![GA versus hill climbing by cumulative fitness evaluations](results/reference/experiments/exp6_convergence_evaluations.png)

The GA found a feasible timetable in this run, but hill climbing performed far fewer evaluations. The comparison uses different stopping criteria and budgets, so it does not establish superiority under equal computational effort.

## Repository structure

```text
university-course-scheduling-ga/
├── main.py                  # Interactive console entry point
├── menu.py                  # Tkinter graphical interface
├── ga.py                    # Genetic algorithm and configuration
├── hill_climbing.py          # Hill-climbing baseline
├── constraints.py           # Six hard and five soft constraints
├── fitness.py               # Weighted penalty and fitness
├── data.py                  # Built-in courses, instructors and rooms
├── models.py                # Domain objects and chromosome representation
├── display.py               # Console timetable formatting
├── experiments.py           # Experiment runner and plotting
├── reproduce.py             # Non-interactive reproduction and verification
├── tests/                   # Constraint and deterministic regression tests
├── docs/                    # Course report
├── results/                 # Reference CSVs, plots and final timetable
├── .github/workflows/       # Automated tests and reproduction workflow
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
├── REPRODUCIBILITY.md
├── CITATION.cff
└── README.md
```

The original Python modules stay at the repository root to preserve the course project's imports and launch commands. Newly generated `output/` files are ignored by Git; reference artifacts are versioned in `results/reference/`.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover the constraint counters, fitness scoring, dataset, chromosome copying, crossover isolation, and the seeded GA and hill-climbing regression cases. A GitHub Actions workflow is provided to run tests and reproduce all reference metrics on pushes and pull requests once the repository is published.

## Limitations and future work

The dataset is a predefined course-project dataset, not a live university scheduling system. Each course is assigned one period, the instructor is fixed, and the objective uses manually selected weights. The original experiments use one seed per comparison. Random-reassignment mutation acts per gene, whereas swap mutation acts once per chromosome, so their probabilities do not imply equal numbers of gene changes.

Possible extensions include multi-seed statistical experiments, equal-evaluation-budget algorithm comparisons, adaptive mutation, constraint-aware initialization, and multi-objective optimization.

## Author and citation

**Laith Al-Issa** — COMP338 Artificial Intelligence course project, Birzeit University, 2025/2026.

For academic reference, see [the project report](docs/project-report.pdf) and [CITATION.cff](CITATION.cff). The public copy of the report omits the student number. No open-source license has been selected; please contact the author for permission to reuse or redistribute the project.
