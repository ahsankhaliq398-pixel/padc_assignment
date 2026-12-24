"""
Chapter 4 - Message Passing with MPI (mpi4py)
Scenario: a network of weather stations; each MPI process is one station.
Run:  mpiexec -n 4 python implementation.py
"""
import numpy as np
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()


def report(title, text):
    """Gather text at rank 0 so that output is printed in order."""
    lines = comm.gather(text, root=0)
    if rank == 0:
        print(f"\n=== {title} ===")
        for station, line in enumerate(lines):
            print(f"station {station}: {line}")


def main():
    if size < 2:
        raise SystemExit("Run with at least 2 processes: mpiexec -n 4 python implementation.py")

    report("Hello world", "online")

    # Broadcast: head office sends the settings to everyone
    settings = {"readings": 5, "base_temp": 20} if rank == 0 else None
    settings = comm.bcast(settings, root=0)
    report("Broadcast", f"received {settings}")

    # Scatter: each station gets its own offset
    offsets = [i * 2 for i in range(size)] if rank == 0 else None
    offset = comm.scatter(offsets, root=0)
    temps = settings["base_temp"] + offset + np.arange(settings["readings"])
    report("Scatter", f"offset {offset}, temperatures {temps.tolist()}")

    # Point to point: the last station sends an alert to head office
    if rank == size - 1:
        comm.send(f"max temperature {temps.max()}", dest=0, tag=1)
    if rank == 0:
        print(f"\n=== Point to point ===\nalert: {comm.recv(source=size - 1, tag=1)}")

    # Deadlock: if both neighbours call recv() first, both wait for ever.
    # sendrecv() does the two operations together and avoids that.
    right, left = (rank + 1) % size, (rank - 1) % size
    neighbour_max = comm.sendrecv(int(temps.max()), dest=right, source=left)
    report("Deadlock-free exchange", f"station {left} has max {neighbour_max}")

    # Gather: head office collects the averages
    averages = comm.gather(float(temps.mean()), root=0)
    if rank == 0:
        print(f"\n=== Gather ===\naverages: {averages}")

    # Alltoall: every station sends one value to every station
    outgoing = (rank + 1) * np.arange(size, dtype=np.int64)
    incoming = np.empty(size, dtype=np.int64)
    comm.Alltoall(outgoing, incoming)
    report("Alltoall", f"sent {outgoing.tolist()}, received {incoming.tolist()}")

    # Reduce: element-wise sum of all readings
    totals = np.zeros_like(temps)
    comm.Reduce(temps, totals, op=MPI.SUM, root=0)
    if rank == 0:
        print(f"\n=== Reduce ===\nsum of readings: {totals.tolist()}")

    # Virtual topology: arrange the stations on a wrap-around grid
    dims = MPI.Compute_dims(size, 2)
    grid = comm.Create_cart(dims, periods=(True, True))
    row, col = grid.Get_coords(grid.Get_rank())
    up, down = grid.Shift(0, 1)
    west, east = grid.Shift(1, 1)
    report(f"Virtual topology {dims[0]}x{dims[1]}",
           f"at ({row},{col}) up={up} down={down} left={west} right={east}")


if __name__ == "__main__":
    main()
