import random
import time
from dataclasses import dataclass
from typing import Optional

from fitness import evaluate
from ga import random_chromosome
from models import DAYS, TIMES


@dataclass
class HillClimbingConfig:
    #HC parameters
    max_iterations: int = 2000
    neighbors_per_step: int = 15
    restarts: int = 5
    w_h: int = 100
    w_s: int = 10
    seed: Optional[int] = None


class HillClimbingResult:
    def __init__(
        self,
        best,
        history,
        iterations_run,
        runtime_seconds,
        evaluation_history,
        evaluations_run,
    ):
        self.best = best
        self.history = history
        self.iterations_run = iterations_run
        self.runtime_seconds = runtime_seconds
        self.evaluation_history = evaluation_history
        self.evaluations_run = evaluations_run


def _neighbor(chrom, room_ids):
    #copy a chrom, make a neighbor by either changing day/time or room or swapping two genes randomly
    candidate = chrom.copy_chromosome()
    i = random.randrange(len(candidate.genes))
    move = random.choice(["day_time", "room", "swap"])

    if move == "day_time" or len(candidate.genes) < 2:
        candidate.genes[i].day_idx = random.randrange(len(DAYS))
        candidate.genes[i].time_idx = random.randrange(len(TIMES))
    elif move == "room":
        candidate.genes[i].room_id = random.choice(room_ids)
    else:
        j = random.randrange(len(candidate.genes))
        temp= candidate.genes[i]
        candidate.genes[i]=candidate.genes[j]
        candidate.genes[j]=temp
       

    return candidate


def run_hill_climbing(courses, rooms, instructors, cfg):
    if cfg.seed is not None:
        random.seed(cfg.seed)

    room_ids = list(rooms.keys())
    start = time.time()
    global_best = None
    history = []
    evaluation_history = []
    total_iterations = 0
    evaluation_count = 0
    iterations_per_restart = cfg.max_iterations // cfg.restarts

    for _ in range(cfg.restarts):
        current = random_chromosome(courses, room_ids)
        evaluate(current, courses, rooms, instructors, cfg.w_h, cfg.w_s)
        evaluation_count += 1

        if global_best is None or current.fitness > global_best.fitness:
            global_best = current.copy_chromosome()

        for _ in range(iterations_per_restart):
            total_iterations += 1
            candidates = []

            for _ in range(cfg.neighbors_per_step):
                candidate = _neighbor(current, room_ids)
                evaluate(candidate, courses, rooms, instructors, cfg.w_h, cfg.w_s)
                evaluation_count += 1
                candidates.append(candidate)

            best_candidate = max(candidates, key=lambda chrom: chrom.fitness)

            if best_candidate.fitness>current.fitness:
                current = best_candidate
            else:
                if current.fitness>global_best.fitness:
                    global_best = current.copy_chromosome()
                history.append(global_best.fitness)
                evaluation_history.append(evaluation_count)
                break

            if current.fitness>global_best.fitness:
                global_best = current.copy_chromosome()

            history.append(global_best.fitness)
            evaluation_history.append(evaluation_count)

            if global_best.hard_violations == 0 and global_best.soft_violations <= 3:
                break

    runtime = time.time() - start
    return HillClimbingResult(
        global_best,
        history,
        total_iterations,
        runtime,
        evaluation_history,
        evaluation_count,
    )
