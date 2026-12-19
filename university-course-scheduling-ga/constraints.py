
# Implements the 6 hard constraints and 5 soft constraints.

def h1_instructor_conflict(chrom, courses):
    # Instructor can't tech more than one course at the same day AND time
    conflicts = 0
    seen = set()

    for course, gene in zip(courses, chrom.genes):
        slot = (course.instructor_id, gene.day_idx, gene.time_idx)
        if slot in seen:
            conflicts += 1
        else:
            seen.add(slot)

    return conflicts


def h2_room_conflict(chrom, courses):
    # Room can't have more than one course at the same day AND time
    conflicts = 0
    seen = set()

    for gene in chrom.genes:
        slot = (gene.room_id, gene.day_idx, gene.time_idx)
        if slot in seen:
            conflicts += 1
        else:
            seen.add(slot)

    return conflicts


def h3_student_conflict(chrom, courses):
    # Courses required by the same student group can not overlap.
    conflicts = 0
    seen = set()

    for course, gene in zip(courses, chrom.genes):
        for group_id in course.group_ids:
            slot = (group_id, gene.day_idx, gene.time_idx)
            if slot in seen:
                conflicts += 1
            else:
                seen.add(slot)

    return conflicts


def h4_room_capacity(chrom, courses, rooms):
    # number of students can not exceed room capacity
    conflicts = 0

    for course, gene in zip(courses, chrom.genes):
        if course.students > rooms[gene.room_id].capacity:
            conflicts += 1

    return conflicts


def h5_room_type(chrom, courses, rooms):
     # A lab course must be assigned to a LAB. A lecture course must be assigned to a Lecture room
    conflicts = 0

    for course, gene in zip(courses, chrom.genes):
        room_type = rooms[gene.room_id].room_type
        if course.course_type == "Lab" and room_type != "Lab":
            conflicts += 1
        if course.course_type == "Lecture" and room_type == "Lab":
            conflicts += 1

    return conflicts


def h6_instructor_availability(chrom, courses, instructors):
    # You can't assign a course to an unavilable instructor 
    conflicts = 0

    for course, gene in zip(courses, chrom.genes):
        instructor = instructors[course.instructor_id]
        assigned_slot = (gene.day_idx, gene.time_idx)
        if assigned_slot in instructor.unavailable:
            conflicts += 1

    return conflicts


def total_hard_violations(chrom, courses, rooms, instructors):
    return (
        h1_instructor_conflict(chrom, courses)
        + h2_room_conflict(chrom, courses)
        + h3_student_conflict(chrom, courses)
        + h4_room_capacity(chrom, courses, rooms)
        + h5_room_type(chrom, courses, rooms)
        + h6_instructor_availability(chrom, courses, instructors)
    )


def s1_avoid_early(chrom, courses):
    # early classes (8:00) should be penalized
    return sum(gene.time_idx == 0 for gene in chrom.genes)


def s2_avoid_late(chrom, courses):
    # Late classes (11:00) should be penalized
    return sum(gene.time_idx == 3 for gene in chrom.genes)


def s3_student_gaps(chrom, courses):
    # Count Gaps in a group's scheduale between first and last class on each day.

    group_days = []

    for course, gene in zip(courses, chrom.genes):
        for group_id in course.group_ids:
            key = (group_id, gene.day_idx)
            if key not in group_days:
                group_days.append(key)

    gaps = 0
    for group_id, day_idx in group_days:
        times = []
        for course, gene in zip(courses, chrom.genes):
            if gene.day_idx == day_idx and group_id in course.group_ids:
                times.append(gene.time_idx)

        times = sorted(set(times))
        if len(times) > 1:
            gaps += times[-1] - times[0] + 1 - len(times)

    return gaps


def s4_instructor_preference(chrom, courses, instructors):
    # Penalize courses outside the instructor time preference.
    penalty = 0

    for course, gene in zip(courses, chrom.genes):
        prefers_first_half = instructors[course.instructor_id].prefers_morning
        scheduled_first_half = gene.time_idx < 2
        if prefers_first_half != scheduled_first_half:
            penalty += 1

    return penalty


def s5_minimize_working_days(chrom, courses):
    # penalize a student group schedule spreading across more than 4 days
    groups = []
    for course in courses:
        for group_id in course.group_ids:
            if group_id not in groups:
                groups.append(group_id)

    penalty = 0
    for group_id in groups:
        days = set()
        for course, gene in zip(courses, chrom.genes):
            if group_id in course.group_ids:
                days.add(gene.day_idx)

        if len(days) > 4:
            penalty += len(days) - 4

    return penalty


def total_soft_violations(chrom, courses, instructors):
    return (
        s1_avoid_early(chrom, courses)
        + s2_avoid_late(chrom, courses)
        + s3_student_gaps(chrom, courses)
        + s4_instructor_preference(chrom, courses, instructors)
        + s5_minimize_working_days(chrom, courses)
    )
