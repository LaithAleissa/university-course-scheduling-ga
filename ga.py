#Genetic Algorithm implementation

import random
from dataclasses import dataclass
from typing import Optional

from fitness import evaluate
from models import Chromosome, Gene, DAYS, TIMES


@dataclass
class GAConfig:
    # GA parameters
    population_size: int = 100
    generations: int = 500
    crossover_rate: float = 0.80
    mutation_rate: float = 0.05
    elitism_fraction: float = 0.05
    tournament_size: int = 4
    selection: str = "tournament"
    crossover: str = "two_point"
    mutation: str = "random"
    no_improve_limit: int = 50
    acceptable_soft: int = 5
    w_h: int = 100
    w_s: int = 10
    seed: Optional[int] = None
    verbose: bool = False


def random_gene(room_ids):
    day = random.randrange(len(DAYS))
    time = random.randrange(len(TIMES))
    room = random.choice(room_ids)
    return Gene(day, time, room)


def random_chromosome(courses, room_ids):
    genes = [random_gene(room_ids) for _ in courses]
    return Chromosome(genes)


def initial_population(size, courses, room_ids):
    return [random_chromosome(courses, room_ids) for _ in range(size)]


############################## Selection
def tournament_selection(pop, k):
    contenders = random.sample(pop, min(k, len(pop)))
    return max(contenders, key=lambda chrom: chrom.fitness)


def roulette_selection(pop):
    total_fitness = sum(chrom.fitness for chrom in pop)
    if total_fitness <= 0:
        return random.choice(pop)

    pick = random.uniform(0.0, 1.0)
    running = 0.0
    for chrom in pop:
        running += chrom.fitness / total_fitness
        if running >= pick:
            return chrom

    # Floating-point rounding can leave a very small remainder.
    return pop[-1]


def select_parent(pop, cfg):
    if cfg.selection == "roulette":
        return roulette_selection(pop)
    return tournament_selection(pop, cfg.tournament_size)

########################## Crossover

def one_point_crossover(p1, p2):
    n = len(p1.genes)
    if n < 2:
        return p1.copy_chromosome(), p2.copy_chromosome()

    cut = random.randint(1, n - 1)
    child1 = []
    child2 = []

    for i in range(n):
        g1 = p1.genes[i]
        g2 = p2.genes[i]
        if i < cut:
            child1.append(Gene(g1.day_idx, g1.time_idx, g1.room_id))
            child2.append(Gene(g2.day_idx, g2.time_idx, g2.room_id))
        else:
            child1.append(Gene(g2.day_idx, g2.time_idx, g2.room_id))
            child2.append(Gene(g1.day_idx, g1.time_idx, g1.room_id))

    return Chromosome(child1), Chromosome(child2)


def two_point_crossover(p1, p2):
    n = len(p1.genes)
    if n < 3:
        return one_point_crossover(p1, p2)

    a, b = sorted(random.sample(range(1, n), 2))
    child1 = []
    child2 = []

    for i in range(n):
        g1 = p1.genes[i]
        g2 = p2.genes[i]
        if a <= i < b:
            child1.append(Gene(g2.day_idx, g2.time_idx, g2.room_id))
            child2.append(Gene(g1.day_idx, g1.time_idx, g1.room_id))
        else:
            child1.append(Gene(g1.day_idx, g1.time_idx, g1.room_id))
            child2.append(Gene(g2.day_idx, g2.time_idx, g2.room_id))

    return Chromosome(child1), Chromosome(child2)


def crossover(p1, p2, cfg):
    if random.random() > cfg.crossover_rate:
        return p1.copy_chromosome(), p2.copy_chromosome()

    if cfg.crossover == "one_point":
        return one_point_crossover(p1, p2)
    return two_point_crossover(p1, p2)

############## Mutation

def mutate_random_reassignment(chrom, room_ids, rate):
    for gene in chrom.genes:
        if random.random() < rate:
            if random.random() < 0.5:
                gene.day_idx = random.randrange(len(DAYS))
                gene.time_idx = random.randrange(len(TIMES))
            else:
                gene.room_id = random.choice(room_ids)


def mutate_swap(chrom, room_ids, rate):
    if len(chrom.genes) < 2 or random.random() >= rate:
        return

    i, j = random.sample(range(len(chrom.genes)), 2)
    chrom.genes[i], chrom.genes[j] = chrom.genes[j], chrom.genes[i]


def mutate(chrom, room_ids, cfg):
    if cfg.mutation == "swap":
        mutate_swap(chrom, room_ids, cfg.mutation_rate)
    else:
        mutate_random_reassignment(chrom, room_ids, cfg.mutation_rate)

######################## Elitism
def apply_elitism(pop, cfg):
    elite_count = max(1, int(round(cfg.elitism_fraction * len(pop))))
    ranked = sorted(pop, key=lambda chrom: chrom.fitness, reverse=True)
    return [ranked[i].copy_chromosome() for i in range(elite_count)]

########################## GA main loop

class GAResult:
    def __init__(
        self,
        best,
        history,
        generations_run,
        termination_reason,
        evaluation_history,
        evaluations_run,):

        self.best = best
        self.history = history
        self.generations_run = generations_run
        self.termination_reason = termination_reason
        self.evaluation_history = evaluation_history
        self.evaluations_run = evaluations_run


def run_ga(courses, rooms, instructors, cfg):
    if cfg.seed is not None:
        random.seed(cfg.seed)

    room_ids = list(rooms.keys())
    population = initial_population(cfg.population_size, courses, room_ids)

    evaluation_count = 0
    for chrom in population:
        evaluate(chrom, courses, rooms, instructors, cfg.w_h, cfg.w_s)
        evaluation_count += 1

    best = max(population, key=lambda chrom: chrom.fitness).copy_chromosome()
    history = [best.fitness]
    evaluation_history = [evaluation_count]
    no_improve = 0

    for generation in range(1, cfg.generations + 1):
        new_population = apply_elitism(population, cfg)

        while len(new_population) < cfg.population_size:
            p1 = select_parent(population, cfg)
            p2 = select_parent(population, cfg)
            c1, c2 = crossover(p1, p2, cfg)

            mutate(c1,room_ids,cfg)
            mutate(c2,room_ids,cfg)

            evaluate(c1,courses,rooms,instructors,cfg.w_h,cfg.w_s)
            evaluation_count += 1
            evaluate(c2, courses, rooms, instructors, cfg.w_h, cfg.w_s)
            evaluation_count += 1

            new_population.append(c1)
            if len(new_population)<cfg.population_size:
                new_population.append(c2)

        population = new_population
        generation_best = max(population, key=lambda chrom: chrom.fitness)

        if generation_best.fitness>best.fitness:
            best = generation_best.copy_chromosome()
            no_improve =0
        else:
            no_improve += 1

        history.append(best.fitness)
        evaluation_history.append(evaluation_count)

        if cfg.verbose and (generation == 1 or generation % 50== 0):
            print(
                f"  gen {generation:4d}  best_fitness={best.fitness:.5f}  "
                f"H={best.hard_violations} S={best.soft_violations}"
            )

        if best.hard_violations == 0 and best.soft_violations <= cfg.acceptable_soft:
            return GAResult(
                best,
                history,
                generation,
                "acceptable_solution_found",
                evaluation_history,
                evaluation_count,
            )

        if no_improve >= cfg.no_improve_limit:
            return GAResult(
                best,
                history,
                generation,
                "no_improvement_limit",
                evaluation_history,
                evaluation_count,
            )

    return GAResult(
        best,
        history,
        cfg.generations,
        "max_generations",
        evaluation_history,
        evaluation_count,
    )
