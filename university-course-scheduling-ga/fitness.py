#Fitness Evaluation

from constraints import total_hard_violations, total_soft_violations
W_H = 100
W_S = 10
def evaluate(chrom, courses, rooms, instructors, w_h=W_H, w_s=W_S):
    hard = total_hard_violations(chrom, courses, rooms, instructors)
    soft = total_soft_violations(chrom, courses, instructors)
    penalty = w_h * hard + w_s * soft

    chrom.hard_violations = hard
    chrom.soft_violations = soft
    chrom.penalty = penalty
    chrom.fitness = 1.0 / (1.0 + penalty)
    return chrom
