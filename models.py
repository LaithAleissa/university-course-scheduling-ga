DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
TIMES = ["08:00", "09:00", "10:00", "11:00"]


class Course:
    def __init__(self, course_id, name, students, instructor_id, course_type, group_ids=None):
        self.id = course_id
        self.name = name
        self.students = students
        self.instructor_id = instructor_id
        self.course_type = course_type
        self.group_ids = [] if group_ids is None else group_ids


class Instructor:
    def __init__(self, instructor_id, name, prefers_morning=True):
        self.id = instructor_id
        self.name = name
        # The available timetable only has four periods. This flag separates
        # instructors who prefer the first half from those who prefer the second.
        self.prefers_morning = prefers_morning
        self.unavailable = []


class Room:
    def __init__(self, room_id, capacity, room_type):
        self.id = room_id
        self.capacity = capacity
        self.room_type = room_type


class TimeSlot:
    def __init__(self, day_idx, time_idx):
        self.day_idx = day_idx
        self.time_idx = time_idx

    def get_day_name(self):
        return DAYS[self.day_idx]

    def get_time_string(self):
        return TIMES[self.time_idx]


class Gene:
    def __init__(self, day_idx, time_idx, room_id):
        self.day_idx = day_idx
        self.time_idx = time_idx
        self.room_id = room_id

    def get_time_key(self):
        return self.day_idx, self.time_idx


class Chromosome:
    def __init__(self, genes):
        self.genes = genes
        self.fitness = 0.0
        self.penalty = 0.0
        self.hard_violations = 0
        self.soft_violations = 0

    def copy_chromosome(self):
        genes = [Gene(g.day_idx, g.time_idx, g.room_id) for g in self.genes]
        copied = Chromosome(genes)
        copied.fitness = self.fitness
        copied.penalty = self.penalty
        copied.hard_violations = self.hard_violations
        copied.soft_violations = self.soft_violations
        return copied
