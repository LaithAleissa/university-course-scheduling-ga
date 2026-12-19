import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from constraints import (s1_avoid_early, s2_avoid_late, s3_student_gaps,s4_instructor_preference,s5_minimize_working_days,)
from data import INSTRUCTORS, ROOMS, build_courses
from display import print_timetable
from ga import GAConfig, run_ga


OUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def plot_single_run(history, path):
    os.makedirs(OUT_DIR, exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.plot(history)
    plt.xlabel("Generation")
    plt.ylabel("Best Fitness")
    plt.title("Fitness Convergence")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=130)
    plt.close()
    print(f"\nConvergence graph saved to: {path}")


def ask_int(prompt, default, minimum=None, maximum=None):
    while True:
        raw = input(f"{prompt} [{default}]: ").strip()
        if not raw:
            return default

        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue

        if minimum is not None and value<minimum:
            print(f"  Minimum allowed value is {minimum}.")
            continue
        if maximum is not None and value>maximum:
            print(f"  Maximum allowed value is {maximum}.")
            continue
        return value


def ask_float(prompt, default, minimum=None, maximum=None):
    while True:
        raw = input(f"{prompt} [{default}]: ").strip()
        if not raw:
            return default

        try:
            value = float(raw)
        except ValueError:
            print("  Please enter a number.")
            continue

        if minimum is not None and value < minimum:
            print(f"  Minimum allowed value is {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"  Maximum allowed value is {maximum}.")
            continue
        return value


def ask_yes_no(prompt, default):
    suffix = "Y/n" if default else "y/N"
    while True:
        raw = input(f"{prompt} [{suffix}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y","yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("  Please type y or n.")


def ask_choice(prompt, options, default_index):
    print(prompt)
    for i, option in enumerate(options, start=1):
        marker = " (default)" if i - 1 == default_index else ""
        print(f"  {i}) {option}{marker}")

    while True:
        raw = input("Pick a number, or press Enter for default: ").strip()
        if not raw:
            return options[default_index]

        try:
            choice = int(raw)
        except ValueError:
            print("  Please enter one of the listed numbers.")
            continue

        if 1 <= choice <= len(options):
            return options[choice - 1]
        print("  Please enter one of the listed numbers.")


def pause():
    input("\nPress Enter to go back to the menu...")


def configure_ga_interactively():
    print("\nSet up the GA. Press Enter to keep any default value.\n")

    num_courses = ask_int("Number of courses (10-50)", 20, 10, 50)
    cfg = GAConfig()
    cfg.population_size =ask_int("Population size", cfg.population_size, 1)
    cfg.generations = ask_int("Max generations", cfg.generations, 1)
    cfg.crossover_rate = ask_float("Crossover rate (0.0 - 1.0)", cfg.crossover_rate, 0.0, 1.0)
    cfg.mutation_rate = ask_float("Mutation rate (0.0 - 1.0)", cfg.mutation_rate, 0.0, 1.0)
    cfg.elitism_fraction = ask_float("Elitism fraction (0.0 - 1.0)", cfg.elitism_fraction, 0.0, 1.0)
    cfg.tournament_size = ask_int("Tournament size", cfg.tournament_size, 1)

    print()
    cfg.selection=ask_choice("Selection strategy:", ["tournament", "roulette"], 0)
    print()
    cfg.crossover=ask_choice("Crossover strategy:", ["one_point", "two_point"], 1)
    print()
    cfg.mutation=ask_choice("Mutation strategy:", ["random", "swap"], 0)

    print()
    cfg.acceptable_soft =ask_int(
        "Acceptable soft violations to stop early (H=0)", cfg.acceptable_soft, 0
    )
    cfg.no_improve_limit = ask_int(
        "Stop after this many generations with no improvement", cfg.no_improve_limit, 1
    )
    cfg.seed= ask_int("Random seed", 42)
    cfg.verbose = True
    return num_courses, cfg


def print_soft_breakdown(best, courses):
    values = [
        ("S1 - Early classes",s1_avoid_early(best, courses)),
        ("S2 - Late classes",s2_avoid_late(best, courses)),
        ("S3 - Student gaps",s3_student_gaps(best, courses)),
        ("S4 - Instructor preference",s4_instructor_preference(best, courses, INSTRUCTORS)),
        ("S5 - Working days",s5_minimize_working_days(best, courses)),
    ]

    print("\nSOFT VIOLATION BREAKDOWN")
    print("-" * 40)
    for label, value in values:
        print(f"{label:<28}: {value}")
    print(f"{'Total soft violations':<28}: {sum(value for _, value in values)}")


def run_single_ga_flow():
    print("\n" + "=" * 70)
    print("Run the Genetic Algorithm")
    print("=" * 70)

    use_defaults = ask_yes_no(
        "Use the default settings? (20 courses, population 100, 500 generations)", True
    )

    if use_defaults:
        num_courses = 20
        cfg = GAConfig(seed=42, verbose=True)
    else:
        num_courses, cfg = configure_ga_interactively()

    courses = build_courses(num_courses)
    print(f"\nRunning the GA on {len(courses)} courses ...\n")
    result = run_ga(courses, ROOMS, INSTRUCTORS, cfg)

    print(f"\nTermination reason: {result.termination_reason}")
    print(f"Generations run   : {result.generations_run}\n")
    print("=" * 70)
    print("FINAL TIMETABLE")
    print("=" * 70)
    print_timetable(result.best, courses, INSTRUCTORS, ROOMS)
    print_soft_breakdown(result.best, courses)

    plot_single_run(result.history, os.path.join(OUT_DIR, "main_convergence.png"))
    pause()


def run_full_experiments_flow():
    print("\n" + "=" * 70)
    print("Run the full experiment suite")
    print("=" * 70)
    print("Experiment 4 always tests 10, 20, 30, 40 and 50 courses.")
    print("The selected base size is used for experiments 1, 2, 3, 5 and 6.\n")

    generations = ask_int("Generations per configuration", 150, 1)
    seed = ask_int("Random seed", 1)
    num_courses = ask_int("Base dataset size", 20, 10, 50)

    from experiments import run_all_experiments

    run_all_experiments(generations, seed, num_courses)
    print("\nAll experiments finished. CSV files and plots are in output/.")
    pause()


def run_single_experiment_flow():
    print("\n" + "=" * 70)
    print("Run one experiment")
    print("=" * 70)

    labels = [
        "Experiment 1 - Population Size",
        "Experiment 2 - Mutation Rate",
        "Experiment 3 - Crossover Rate",
        "Experiment 4 - Dataset Size",
        "Advanced A/B/C - Strategy Comparison",
        "Advanced D - GA vs Hill Climbing", ]
    for i, label in enumerate(labels, start=1):
        print(f"  {i}) {label}")

    choice = ask_int("\nWhich experiment", 1, 1, len(labels))
    generations = ask_int("Generations per configuration", 150, 1)
    seed = ask_int("Random seed", 1)

    import experiments as exp

    if choice == 4:
        exp.experiment_dataset_size(generations, seed)
    else:
        num_courses = ask_int("Base dataset size", 20, 10, 50)
        courses = build_courses(num_courses)

        if choice == 1:
            exp.experiment_population_size(courses,generations, seed)
        elif choice == 2:
            exp.experiment_mutation_rate(courses,generations, seed)
        elif choice == 3:
            exp.experiment_crossover_rate(courses,generations,seed)
        elif choice == 5:
            exp.experiment_strategy_comparisons(courses,generations, seed)
        else:
            exp.experiment_ga_vs_hill_climbing(courses,generations, seed)

    print("\nDone. Check output/ for the generated results.")
    pause()


def main():
    while True:
        print("\n" + "=" * 70)
        print("University Course Scheduling - Genetic Algorithm")
        print("=" * 70)
        print("  1) Run the Genetic Algorithm once")
        print("  2) Run the full experiment suite")
        print("  3) Run one specific experiment")
        print("  4) Exit")

        choice = input("\nChoose an option [1-4]: ").strip()
        if choice == "1":
            run_single_ga_flow()
        elif choice == "2":
            run_full_experiments_flow()
        elif choice == "3":
            run_single_experiment_flow()
        elif choice == "4":
            print("Goodbye.")
            break
        else:
            print("Please enter a number from 1 to 4.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted, goodbye.")
    except EOFError:
        print("\n\nNo more input, goodbye.")
