# Chapter 1: Getting Started with Parallel Computing and Python

**Scenario:** An exam office processes the results of several classes.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| Classes and inheritance | `Student`, `ScholarshipStudent` |
| Lists and dictionaries | student list, grade counts |
| if / for / while | `grade()`, `process_class()` |
| File handling | `save_report()` |
| Serial, threads, processes | `run_serial()`, `run_workers()`, `run_processes()` |

## How to run
```bash
python implementation.py
```

## Notes
Timings differ between computers. This job is small, so process start-up time can hide the gain; increase `WORK` to compare. In standard CPython the GIL stops threads from speeding up CPU work.
