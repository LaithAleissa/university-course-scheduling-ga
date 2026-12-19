
#prints a chromosome as a readable timetable.


from models import DAYS, TIMES


def print_timetable(chrom, courses, instructors, rooms):
    rows = []

    for course, gene in zip(courses, chrom.genes):
        rows.append(
            (
                DAYS[gene.day_idx],
                TIMES[gene.time_idx],
                course.id,
                course.name,
                instructors[course.instructor_id].name,
                gene.room_id,
            )
        )

    #sort by day then time
    rows.sort(key=lambda row: (DAYS.index(row[0]), TIMES.index(row[1]))) #this is a trick that I've recentely learned for sorting, very useful as a matter of fact
    headers = ["Day", "Time", "ID", "Course", "Instructor", "Room"]


    #Storing the maximum width at each column in order ro print a good looking table
    widths = []
    for col in range(len(headers)):
        widths.append(max(len(headers[col]), *(len(str(row[col])) for row in rows)))

    def print_row(row):
        cells = [str(value).ljust(widths[i]) for i, value in enumerate(row)]
        line = " | ".join(cells)
        print(line)

    print_row(headers)
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print_row(row)

    print()
    print(f"Courses scheduled: {len(courses)}/{len(courses)}")
    print(f"Hard violations : {chrom.hard_violations}")
    print(f"Soft violations : {chrom.soft_violations}")
    print(f"Final penalty   : {chrom.penalty}")
    print(f"Best fitness    : {chrom.fitness:.5f}")
