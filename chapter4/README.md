# Chapter 4: Message Passing with MPI

**Scenario:** A network of weather stations; each MPI process is one station.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| Hello world, ranks | `report("Hello world", ...)` |
| Broadcast | settings |
| Scatter | temperature offsets |
| Point to point | alert from the last station |
| Avoiding deadlock | `sendrecv()` ring |
| Gather | averages |
| Alltoall | station exchange |
| Reduce | sum of readings |
| Virtual topology | Cartesian grid |

## How to run
```bash
pip install mpi4py numpy
mpiexec -n 4 python implementation.py
```

## Notes
An MPI runtime is also needed: MS-MPI on Windows, or Open MPI / MPICH on Linux and macOS. Use at least 2 processes.
