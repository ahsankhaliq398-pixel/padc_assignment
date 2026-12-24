"""
Chapter 1 - Getting Started with Parallel Computing and Python
Scenario: an exam office processes the results of several classes.
"""
import multiprocessing
import os
import random
import tempfile
import threading
import time

CLASSES = ["CS-A", "CS-B", "SE-A", "SE-B"]
WORK = 400_000  # extra CPU work per class, so that timing is visible


class Student:
    pass_mark = 50  # class attribute shared by all students

    def __init__(self, roll, marks):
        self.roll = roll
        self.marks = marks

    def grade(self):
        if self.marks >= 80:
            return "A"
        elif self.marks >= 65:
            return "B"
        elif self.marks >= self.pass_mark:
            return "C"
        return "F"


class ScholarshipStudent(Student):  # inheritance
    pass_mark = 60


def process_class(name, results):
    """Creates the students of one class and stores a summary in results."""
    rng = random.Random(name)  # same data on every run
    students = [Student(i, rng.randint(20, 100)) for i in range(1, 31)]
    students[0] = ScholarshipStudent(1, students[0].marks)

    total, i = 0, 0
    while i < len(students):
        total += students[i].marks
        i += 1

    grades = {}
    for s in students:
        grades[s.grade()] = grades.get(s.grade(), 0) + 1

    sum(rng.random() for _ in range(WORK))  # CPU-bound "verification"
    results.append((name, round(total / len(students), 2), dict(sorted(grades.items()))))


def run_serial():
    results = []
    for name in CLASSES:
        process_class(name, results)
    return results


def run_workers(worker_type, results):
    workers = [worker_type(target=process_class, args=(name, results)) for name in CLASSES]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    return sorted(results)


def run_processes():
    with multiprocessing.Manager() as manager:
        return run_workers(multiprocessing.Process, manager.list())


def timed(label, function):
    start = time.perf_counter()
    result = function()
    print(f"{label:<10} {time.perf_counter() - start:.3f} s")
    return result


def save_report(results):
    path = os.path.join(tempfile.gettempdir(), "results_report.txt")
    with open(path, "w") as f:
        for name, average, grades in results:
            f.write(f"{name}: average={average}, grades={grades}\n")
    with open(path) as f:
        print(f.read(), end="")
    print(f"Report saved to {path}")


if __name__ == "__main__":
    print("=== Timing: the same job three ways ===")
    serial = timed("Serial", run_serial)
    threaded = timed("Threads", lambda: run_workers(threading.Thread, []))
    processed = timed("Processes", run_processes)
    assert sorted(serial) == threaded == processed

    print("\n=== Report ===")
    save_report(processed)
