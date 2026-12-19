

from models import Course, Instructor, Room


INSTRUCTORS = {
    "I01": Instructor("I01", "Dr. Ahmad", prefers_morning=True),
    "I02": Instructor("I02", "Dr. Sara", prefers_morning=True),
    "I03": Instructor("I03", "Dr. Omar", prefers_morning=False),
    "I04": Instructor("I04", "Dr. Lina", prefers_morning=True),
    "I05": Instructor("I05", "Dr. Nabil", prefers_morning=False),
    "I06": Instructor("I06", "Dr. Rana", prefers_morning=True),
    "I07": Instructor("I07", "Dr. Yousef", prefers_morning=False),
    "I08": Instructor("I08", "Dr. Huda", prefers_morning=True),
    "I09": Instructor("I09", "Dr. Samer", prefers_morning=True),
    "I10": Instructor("I10", "Dr. Reem", prefers_morning=False),
}

# unavailabe slots Stored as (day index, period index).
INSTRUCTORS["I01"].unavailable = [(1, 2)]
INSTRUCTORS["I03"].unavailable = [(0, 0)]
INSTRUCTORS["I05"].unavailable = [(2, 3)]
INSTRUCTORS["I08"].unavailable = [(3, 1)]

ROOMS = {
    "R101": Room("R101", 50, "Lecture"),
    "R102": Room("R102", 40, "Lecture"),
    "R103": Room("R103", 35, "Lecture"),
    "R104": Room("R104", 25, "Lecture"),
    "LAB1": Room("LAB1", 30, "Lab"),
    "LAB2": Room("LAB2", 25, "Lab"),}

# These are in the form of (id, name, students, instructor, type, groups)
_COURSE_DATA = [
    ("C01", "AI", 35, "I01", "Lecture", ["G1"]),
    ("C02", "Database", 40, "I02", "Lecture", ["G1"]),
    ("C03", "Networks", 30, "I03", "Lecture", ["G1"]),
    ("C04", "Operating Systems", 35, "I01", "Lecture", ["G1"]),
    ("C05", "Software Engineering", 45, "I04", "Lecture", ["G2"]),
    ("C06", "Algorithms", 40, "I05", "Lecture", ["G2"]),
    ("C07", "Data Mining", 25, "I06", "Lecture", ["G2"]),
    ("C08", "Computer Graphics", 30, "I07", "Lab", ["G3"]),
    ("C09", "Web Programming", 25, "I08", "Lab", ["G3"]),
    ("C10", "Machine Learning", 35, "I06", "Lecture", ["G3"]),
    ("C11", "Distributed Systems", 30, "I01", "Lecture", ["G1"]),
    ("C12", "Computer Vision", 25, "I02", "Lab", ["G2"]),
    ("C13", "Cybersecurity", 35, "I03", "Lecture", ["G3"]),
    ("C14", "Compilers", 40, "I04", "Lecture", ["G1"]),
    ("C15", "HCI", 30, "I05", "Lecture", ["G2"]),
    ("C16", "Cloud Computing", 35, "I06", "Lecture", ["G3"]),
    ("C17", "Mobile Development", 25, "I07", "Lab", ["G1"]),
    ("C18", "Information Retrieval", 30, "I08", "Lecture", ["G2"]),
    ("C19", "Robotics", 20, "I01", "Lab", ["G3"]),
    ("C20", "Parallel Computing", 35, "I02", "Lecture", ["G1"]),
    ("C21", "Bioinformatics", 25, "I03", "Lecture", ["G2"]),
    ("C22", "Quantum Computing", 30, "I04", "Lecture", ["G3"]),
    ("C23", "Deep Learning", 35, "I05", "Lecture", ["G1"]),
    ("C24", "Natural Language Processing", 30, "I06", "Lecture", ["G2"]),
    ("C25", "Embedded Systems", 25, "I07", "Lab", ["G3"]),
    ("C26", "Big Data Analytics", 40, "I08", "Lecture", ["G1"]),
    ("C27", "Software Testing", 35, "I01", "Lecture", ["G2"]),
    ("C28", "Game Development", 25, "I02", "Lab", ["G3"]),
    ("C29", "Digital Image Processing", 30, "I03", "Lecture", ["G1"]),
    ("C30", "Reinforcement Learning", 25, "I04", "Lecture", ["G2"]),
    ("C31", "Cryptography", 35, "I05", "Lecture", ["G3"]),
    ("C32", "High Performance Computing", 30, "I06", "Lecture", ["G1"]),
    ("C33", "IoT Systems", 25, "I07", "Lab", ["G2"]),
    ("C34", "Blockchain Fundamentals", 35, "I08", "Lecture", ["G3"]),
    ("C35", "Computational Physics", 30, "I01", "Lecture", ["G1"]),
    ("C36", "Advanced Algorithms", 40, "I02", "Lecture", ["G2"]),
    ("C37", "Formal Methods", 25, "I03", "Lecture", ["G3"]),
    ("C38", "Virtual Reality", 20, "I04", "Lab", ["G1"]),
    ("C39", "Wireless Networks", 35, "I05", "Lecture", ["G2"]),
    ("C40", "Information Theory", 30, "I06", "Lecture", ["G3"]),
    ("C41", "Optimization Techniques", 35, "I07", "Lecture", ["G1"]),
    ("C42", "Signal Processing", 30, "I08", "Lecture", ["G2"]),
    ("C43", "Neural Networks", 25, "I01", "Lab", ["G3"]),
    ("C44", "Software Architecture", 40, "I02", "Lecture", ["G1"]),
    ("C45", "Autonomous Systems", 20, "I03", "Lab", ["G2"]),
    ("C46", "Data Visualization", 30, "I04", "Lecture", ["G3"]),
    ("C47", "Cloud Security", 35, "I05", "Lecture", ["G1"]),
    ("C48", "Microservices", 30, "I06", "Lecture", ["G2"]),
    ("C49", "Speech Recognition", 25, "I07", "Lab", ["G3"]),
    ("C50", "Graph Theory Applications", 35, "I08", "Lecture", ["G1"]),]


def build_courses(n=10):
    #returns n courses as specified by Func Recall 
    courses = []
    for cid, name, students, instructor_id, course_type, groups in _COURSE_DATA[:n]:
        courses.append( Course(cid, name, students, instructor_id, course_type, list(groups)))
    return courses
