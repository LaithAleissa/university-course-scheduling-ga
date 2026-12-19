#runs the required experiments and exports the results to CSV files and PNG plots.


import csv
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data import INSTRUCTORS, ROOMS, build_courses
from ga import GAConfig, run_ga
from hill_climbing import HillClimbingConfig, run_hill_climbing


OUT_DIR = os.path.join(os.path.dirname(__file__), "output")
if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)

DEFAULT_ACCEPTABLE_SOFT = 0
DEFAULT_NO_IMPROVE = 120


def _experiment_config(generations, seed):
    cfg = GAConfig()
    cfg.generations = generations
    cfg.seed = seed
    cfg.acceptable_soft = DEFAULT_ACCEPTABLE_SOFT
    cfg.no_improve_limit = DEFAULT_NO_IMPROVE
    return cfg


def _run_one(courses, cfg):
    start = time.time()
    result = run_ga(courses, ROOMS, INSTRUCTORS, cfg)
    runtime=time.time()-start
    return result, runtime


def _save_csv(filename, rows):
    path = os.path.join(OUT_DIR, filename)
    with open(path,"w",newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved: {path}")


def _plot_convergence(histories, title, filename):
    plt.figure(figsize=(8, 5))
    for label, history in histories.items():
        plt.plot(history, label=str(label))

    plt.xlabel("Generation")
    plt.ylabel("Best Fitness")
    plt.title(title)
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()

    path = os.path.join(OUT_DIR, filename)
    plt.savefig(path, dpi=130)
    plt.close()
    print(f"Saved: {path}")


def _ga_row(label_name, label_value, result, runtime):
    return {
        label_name: label_value,
        "Best Fitness": round(result.best.fitness, 5),
        "Hard Violations": result.best.hard_violations,
        "Soft Violations": result.best.soft_violations,
        "Generations Run": result.generations_run,
        "Runtime(s)": round(runtime, 2),
    }


def experiment_population_size(base_courses, generations=150, seed=1):
    #Experiment1
    rows = []
    histories = {}

    for size in [20, 50, 100, 200]:
        cfg = _experiment_config(generations, seed)
        cfg.population_size = size
        result, runtime = _run_one(base_courses, cfg)

        rows.append(_ga_row("Population", size, result, runtime))
        histories[f"pop={size}"] = result.history
        print(
            f"[Pop Size] size={size:4d} fitness={result.best.fitness:.5f} "
            f"H={result.best.hard_violations} runtime={runtime:.2f}s"
        )

    _save_csv("exp1_population_size.csv", rows)
    _plot_convergence(histories, "Experiment 1: Population Size", "exp1_convergence.png")
    return rows


def experiment_mutation_rate(base_courses, generations=150, seed=1):
    #experiment 2
    rows = []
    histories = {}

    for rate in [0.01, 0.05, 0.10, 0.20]:
        cfg = _experiment_config(generations, seed)
        cfg.mutation_rate = rate
        result, runtime = _run_one(base_courses, cfg)

        rows.append(_ga_row("Mutation Rate", rate, result, runtime))
        histories[f"mut={rate}"] = result.history
        print(
            f"[Mutation] rate={rate:.2f} fitness={result.best.fitness:.5f} "
            f"H={result.best.hard_violations} runtime={runtime:.2f}s"
        )

    _save_csv("exp2_mutation_rate.csv", rows)
    _plot_convergence(histories, "Experiment 2: Mutation Rate", "exp2_convergence.png")
    return rows


def experiment_crossover_rate(base_courses, generations=150, seed=1):
    #experiment 3
    rows = []
    histories = {}

    for rate in [0.60, 0.80, 0.90]:
        cfg = _experiment_config(generations, seed)
        cfg.crossover_rate = rate
        result, runtime = _run_one(base_courses, cfg)

        rows.append(_ga_row("Crossover Rate", rate, result, runtime))
        histories[f"cx={rate}"] = result.history
        print(
            f"[Crossover] rate={rate:.2f} fitness={result.best.fitness:.5f} "
            f"H={result.best.hard_violations} runtime={runtime:.2f}s"
        )

    _save_csv("exp3_crossover_rate.csv", rows)
    _plot_convergence(histories, "Experiment 3: Crossover Rate", "exp3_convergence.png")
    return rows


def experiment_dataset_size(generations=150, seed=1):
    #Experiment 4
    rows = []
    histories = {}

    for size in [10, 20, 30, 40, 50]:
        courses = build_courses(size)
        cfg = _experiment_config(generations, seed)
        result, runtime = _run_one(courses, cfg)

        rows.append(_ga_row("Courses", size, result, runtime))
        histories[f"n={size}"] = result.history
        print(
            f"[Dataset Size] n={size:3d} fitness={result.best.fitness:.5f} "
            f"H={result.best.hard_violations} runtime={runtime:.2f}s"
        )

    _save_csv("exp4_dataset_size.csv", rows)
    _plot_convergence(histories, "Experiment 4: Dataset Size", "exp4_convergence.png")

    plt.figure(figsize=(8, 5))
    for label, history in histories.items():
        plt.plot(history, label=str(label))
    plt.yscale("log")
    plt.xlabel("Generation")
    plt.ylabel("Best Fitness (log scale)")
    plt.title("Experiment 4: Dataset Size (log scale)")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "exp4_convergence_log.png"), dpi=130)
    plt.close()

    return rows


def experiment_strategy_comparisons(base_courses, generations=150, seed=1):
    #advance A/B/C strategies
    
    rows = []

    comparisons = [
        (
            "selection",
            [("Tournament selection", "tournament"), ("Roulette selection", "roulette")],
            "Advanced A: Selection (Tournament vs Roulette)",
            "exp5a_selection_convergence.png",),
        (
            "crossover",
            [("One-point crossover", "one_point"), ("Two-point crossover", "two_point")],
            "Advanced B: Crossover (One-point vs Two-point)",
            "exp5b_crossover_convergence.png",
        ),
        (
            "mutation",
            [("Random-reassignment mutation", "random"), ("Swap mutation", "swap")],
            "Advanced C: Mutation (Random-reassignment vs Swap)",
            "exp5c_mutation_convergence.png",),
    ]

    for setting, choices, title, plot_name in comparisons:
        histories = {}
        for name, value in choices:
            cfg = _experiment_config(generations, seed)
            setattr(cfg, setting, value)
            result, runtime = _run_one(base_courses, cfg)

            rows.append(_ga_row("Strategy", name, result, runtime))
            histories[name] = result.history
            print(
                f"[Strategy] {name:<30s} fitness={result.best.fitness:.5f} "
                f"H={result.best.hard_violations} runtime={runtime:.2f}s"
            )

        _plot_convergence(histories, title, plot_name)

    _save_csv("exp5_strategy_comparison.csv", rows)
    return rows


def experiment_ga_vs_hill_climbing(base_courses, generations=150, seed=1):
    # advanced C experiment
    ga_cfg = _experiment_config(generations, seed)
    ga_result, ga_runtime = _run_one(base_courses, ga_cfg)

    hc_cfg = HillClimbingConfig(
        max_iterations=generations * 15,
        restarts=5,
        seed=seed,
    )
    start = time.time()
    hc_result = run_hill_climbing(base_courses, ROOMS, INSTRUCTORS, hc_cfg)
    hc_runtime = time.time() - start

    if ga_result.best is None or hc_result.best is None:
        raise RuntimeError("Algorithm failed to produce a valid chromosome solution.")

    rows = [
        {
            "Algorithm": "Genetic Algorithm",
            "Best Fitness": round(ga_result.best.fitness, 5),
            "Hard Violations": ga_result.best.hard_violations,
            "Soft Violations": ga_result.best.soft_violations,
            "Fitness Evaluations": ga_result.evaluations_run,
            "Runtime(s)": round(ga_runtime, 2),
        },
        {
            "Algorithm": "Hill Climbing",
            "Best Fitness": round(hc_result.best.fitness, 5),
            "Hard Violations": hc_result.best.hard_violations,
            "Soft Violations": hc_result.best.soft_violations,
            "Fitness Evaluations": hc_result.evaluations_run,
            "Runtime(s)": round(hc_runtime, 2),
        },
    ]
    _save_csv("exp6_ga_vs_hillclimbing.csv", rows)

    plt.figure(figsize=(8, 5))
    plt.plot(ga_result.history, label="Genetic Algorithm (per generation)")
    plt.plot(hc_result.history, label="Hill Climbing (per iteration)")
    plt.xlabel("Algorithm-specific iteration")
    plt.ylabel("Best Fitness")
    plt.title("Advanced D: GA vs Hill Climbing")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "exp6_convergence.png"), dpi=130)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(ga_result.evaluation_history, ga_result.history, label="Genetic Algorithm")
    plt.plot(hc_result.evaluation_history, hc_result.history, label="Hill Climbing")
    plt.xlabel("Cumulative Fitness Evaluations")
    plt.ylabel("Best Fitness")
    plt.title("Advanced D: GA vs Hill Climbing by Fitness Evaluations")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "exp6_convergence_evaluations.png"), dpi=130)
    plt.close()

    for row in rows:
        print(
            f"[GA vs HC] {row['Algorithm']:<20s} fitness={row['Best Fitness']} "
            f"H={row['Hard Violations']} runtime={row['Runtime(s)']}s"
        )

    return rows


def run_all_experiments(generations=150, seed=1, num_courses=20):
    base_courses = build_courses(num_courses)

    print(f"\n=== Experiment 1: Population Size (base dataset = {num_courses} courses) ===")
    experiment_population_size(base_courses, generations, seed)
    print("\n=== Experiment 2: Mutation Rate ===")
    experiment_mutation_rate(base_courses, generations, seed)
    print("\n=== Experiment 3: Crossover Rate ===")
    experiment_crossover_rate(base_courses, generations, seed)
    print("\n=== Experiment 4: Dataset Size ===")
    experiment_dataset_size(generations, seed)
    print("\n=== Advanced A/B/C: Strategy Comparisons ===")
    experiment_strategy_comparisons(base_courses, generations, seed)
    print("\n=== Advanced D: GA vs Hill Climbing ===")
    experiment_ga_vs_hill_climbing(base_courses, generations, seed)


if __name__ == "__main__":
    run_all_experiments()
