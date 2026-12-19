"""Regenerate the report's experiments and verify deterministic reference metrics."""
import argparse
import csv
import json
import platform
from dataclasses import asdict
from pathlib import Path

import matplotlib
import experiments as exp
import main
from data import INSTRUCTORS, ROOMS, build_courses
from ga import GAConfig, run_ga
from models import DAYS, TIMES

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'results' / 'reference'


def write_csv(path, headers, rows):
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def reproduce_final(out):
    out.mkdir(parents=True, exist_ok=True)
    cfg = GAConfig(seed=42)
    courses = build_courses(20)
    result = run_ga(courses, ROOMS, INSTRUCTORS, cfg)
    best = result.best
    rows = sorted(zip(courses, best.genes), key=lambda item: (item[1].day_idx, item[1].time_idx))
    write_csv(out / 'timetable.csv', ['Day', 'Time', 'ID', 'Course', 'Instructor', 'Room'],
              [(DAYS[g.day_idx], TIMES[g.time_idx], c.id, c.name,
                INSTRUCTORS[c.instructor_id].name, g.room_id) for c, g in rows])
    metrics = dict(courses=len(courses), hard_violations=best.hard_violations,
                   soft_violations=best.soft_violations, penalty=best.penalty,
                   fitness=round(best.fitness, 5), generations=result.generations_run,
                   termination_reason=result.termination_reason)
    (out / 'summary.json').write_text(json.dumps(metrics, indent=2) + '\n', encoding='utf-8')
    write_csv(out / 'fitness_history.csv', ['Generation', 'Best Fitness', 'Fitness Evaluations'],
              zip(range(len(result.history)), result.history, result.evaluation_history))
    (out / 'config.json').write_text(json.dumps(asdict(cfg), indent=2) + '\n', encoding='utf-8')
    main.OUT_DIR = str(out)
    main.plot_single_run(result.history, str(out / 'main_convergence.png'))
    print(json.dumps(metrics, indent=2))


def reproduce_experiments(out, appendix=False):
    out.mkdir(parents=True, exist_ok=True)
    exp.OUT_DIR = str(out)
    if appendix:
        courses = build_courses(10)
        for run in (exp.experiment_population_size, exp.experiment_mutation_rate,
                    exp.experiment_crossover_rate, exp.experiment_strategy_comparisons):
            run(courses, generations=150, seed=1)
    else:
        exp.run_all_experiments(generations=150, seed=1, num_courses=20)


def csv_metrics(path):
    with path.open(newline='', encoding='utf-8') as file:
        return [{k: v for k, v in row.items() if k != 'Runtime(s)'} for row in csv.DictReader(file)]


def verify(out, sections):
    failures = []
    count = 0
    for section in sections:
        for ref in sorted((REFERENCE / section).glob('*.csv')):
            actual = out / section / ref.name
            count += 1
            if not actual.exists() or csv_metrics(actual) != csv_metrics(ref):
                failures.append(str(actual))
        if section == 'final':
            ref = REFERENCE / section / 'summary.json'
            actual = out / section / 'summary.json'
            count += 1
            if not actual.exists() or json.loads(actual.read_text()) != json.loads(ref.read_text()):
                failures.append(str(actual))
    if failures:
        raise SystemExit('Reference comparison failed:\n' + '\n'.join(failures))
    print(f'PASS: {count} reference files matched (runtime excluded).')


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--section', choices=['all', 'final', 'experiments', 'appendix'], default='all')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'output' / 'reproduced')
    parser.add_argument('--verify', action='store_true', help='Compare results with committed reference metrics.')
    args = parser.parse_args()
    out = args.output_dir.resolve()
    if out == REFERENCE or REFERENCE in out.parents or out in REFERENCE.parents:
        parser.error('Choose an output directory separate from the committed reference results.')
    out.mkdir(parents=True, exist_ok=True)
    sections = ['final', 'experiments', 'appendix'] if args.section == 'all' else [args.section]
    for section in sections:
        if section == 'final':
            reproduce_final(out / section)
        else:
            reproduce_experiments(out / section, appendix=section == 'appendix')
    (out / 'environment.json').write_text(json.dumps({
        'python': platform.python_version(), 'platform': platform.platform(),
        'matplotlib': matplotlib.__version__, 'sections': sections,
    }, indent=2) + '\n', encoding='utf-8')
    if args.verify:
        verify(out, sections)


if __name__ == '__main__':
    cli()
