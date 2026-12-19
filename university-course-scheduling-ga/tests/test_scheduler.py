"""Constraint unit tests and deterministic scheduler regression tests."""
import unittest
from collections import Counter

import constraints as c
from data import INSTRUCTORS, ROOMS, build_courses
from fitness import evaluate
from ga import GAConfig, run_ga, one_point_crossover, two_point_crossover
from hill_climbing import HillClimbingConfig, run_hill_climbing
from models import Chromosome, Course, Gene, Instructor, Room


class ConstraintTests(unittest.TestCase):
    def setUp(self):
        self.courses = [Course('C1', 'A', 30, 'I1', 'Lecture', ['G1']),
                        Course('C2', 'B', 20, 'I1', 'Lab', ['G1'])]
        self.rooms = {'R1': Room('R1', 25, 'Lecture'), 'L1': Room('L1', 30, 'Lab')}
        self.instructors = {'I1': Instructor('I1', 'Instructor')}
        self.instructors['I1'].unavailable = [(0, 0)]
        self.chrom = Chromosome([Gene(0, 0, 'R1'), Gene(0, 0, 'R1')])

    def test_hard_constraints(self):
        ch, co, ro, ins = self.chrom, self.courses, self.rooms, self.instructors
        self.assertEqual(c.h1_instructor_conflict(ch, co), 1)
        self.assertEqual(c.h2_room_conflict(ch, co), 1)
        self.assertEqual(c.h3_student_conflict(ch, co), 1)
        self.assertEqual(c.h4_room_capacity(ch, co, ro), 1)
        self.assertEqual(c.h5_room_type(ch, co, ro), 1)
        self.assertEqual(c.h6_instructor_availability(ch, co, ins), 2)
        self.assertEqual(c.total_hard_violations(ch, co, ro, ins), 7)

    def test_soft_constraints(self):
        ch = Chromosome([Gene(0, 0, 'R1'), Gene(0, 3, 'L1')])
        self.assertEqual(c.s1_avoid_early(ch, self.courses), 1)
        self.assertEqual(c.s2_avoid_late(ch, self.courses), 1)
        self.assertEqual(c.s3_student_gaps(ch, self.courses), 2)
        self.assertEqual(c.s4_instructor_preference(ch, self.courses, self.instructors), 1)
        self.assertEqual(c.s5_minimize_working_days(ch, self.courses), 0)
        courses = [self.courses[0]] * 5
        ch = Chromosome([Gene(day, 1, 'R1') for day in range(5)])
        self.assertEqual(c.s5_minimize_working_days(ch, courses), 1)

    def test_fitness_formula(self):
        result = evaluate(self.chrom, self.courses, self.rooms, self.instructors)
        self.assertEqual(result.hard_violations, 7)
        self.assertEqual(result.soft_violations, 2)
        self.assertEqual(result.penalty, 720)
        self.assertAlmostEqual(result.fitness, 1 / 721)


class SchedulerTests(unittest.TestCase):
    def test_dataset(self):
        courses = build_courses(50)
        self.assertEqual(len({course.id for course in courses}), 50)
        self.assertEqual(len(ROOMS), 6)
        self.assertEqual(len(INSTRUCTORS), 10)
        self.assertEqual(Counter(group for course in courses for group in course.group_ids),
                         {'G1': 18, 'G2': 16, 'G3': 16})
        self.assertTrue(all(course.instructor_id in INSTRUCTORS for course in courses))

    def test_copy_and_crossover_do_not_alias_parent_genes(self):
        p1 = Chromosome([Gene(0, 0, 'R101') for _ in range(4)])
        p2 = Chromosome([Gene(1, 1, 'R102') for _ in range(4)])
        for operator in (one_point_crossover, two_point_crossover):
            child1, child2 = operator(p1, p2)
            self.assertEqual(len(child1.genes), 4)
            self.assertEqual(len(child2.genes), 4)
            child1.genes[0].day_idx = 4
            self.assertEqual(p1.genes[0].day_idx, 0)
            self.assertEqual(p2.genes[0].day_idx, 1)
        copy = p1.copy_chromosome()
        copy.genes[0].room_id = 'LAB1'
        self.assertEqual(p1.genes[0].room_id, 'R101')

    def test_final_run(self):
        courses = build_courses(20)
        result = run_ga(courses, ROOMS, INSTRUCTORS, GAConfig(seed=42))
        self.assertEqual(len(result.best.genes), 20)
        self.assertEqual(c.total_hard_violations(result.best, courses, ROOMS, INSTRUCTORS), 0)
        self.assertEqual(c.total_soft_violations(result.best, courses, INSTRUCTORS), 5)
        self.assertEqual(result.generations_run, 67)
        self.assertEqual(result.termination_reason, 'acceptable_solution_found')
        self.assertEqual(result.history, sorted(result.history))
        self.assertEqual(len(result.history), len(result.evaluation_history))

    def test_hill_climbing_baseline(self):
        result = run_hill_climbing(build_courses(20), ROOMS, INSTRUCTORS,
                                   HillClimbingConfig(max_iterations=2250, seed=1))
        self.assertEqual((result.best.hard_violations, result.best.soft_violations), (4, 17))
        self.assertEqual(result.evaluations_run, 1145)
        self.assertEqual(result.history, sorted(result.history))


if __name__ == '__main__':
    unittest.main()
