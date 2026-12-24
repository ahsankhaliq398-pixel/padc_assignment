"""
Chapter 3 - Process-Based Parallelism
Scenario: a bakery where every worker is a separate process.
"""
import multiprocessing as mp
import time

ORDERS = 8
STOP = None  # sentinel: "no more work"


def log(message):
    print(f"[{mp.current_process().name}] {message}", flush=True)


class Baker(mp.Process):
    """Process subclass: takes orders from a queue and sends bread through a pipe."""

    def __init__(self, name, orders, oven_pipe, pipe_lock, opening):
        super().__init__(name=name)
        self.orders = orders
        self.oven_pipe = oven_pipe
        self.pipe_lock = pipe_lock
        self.opening = opening

    def run(self):
        self.opening.wait()  # barrier: all bakers start together
        log("shift started")
        while (order := self.orders.get()) is not STOP:
            time.sleep(0.1)
            with self.pipe_lock:  # two processes share one pipe end
                self.oven_pipe.send(order)
            log(f"baked order {order}")


def packer(oven_pipe, packed, count):
    for _ in range(count):
        order = oven_pipe.recv()
        packed.put(order)
        log(f"packed order {order}")


def price(order):
    return order, 100 + order * 10


def music_player():
    """Daemon process: background task that must not keep the bakery open."""
    while True:
        time.sleep(0.2)


def broken_mixer():
    time.sleep(60)  # hangs, so it has to be terminated


def main():
    log("bakery opening")
    orders, packed = mp.Queue(), mp.Queue()
    receive_end, send_end = mp.Pipe(duplex=False)
    pipe_lock = mp.Lock()
    opening = mp.Barrier(2)

    radio = mp.Process(name="Radio", target=music_player, daemon=True)
    radio.start()

    mixer = mp.Process(name="Mixer", target=broken_mixer)
    mixer.start()
    log(f"mixer alive: {mixer.is_alive()}")
    mixer.terminate()
    mixer.join()
    log(f"mixer terminated, alive: {mixer.is_alive()}, exit code: {mixer.exitcode}")

    bakers = [Baker(f"Baker-{n}", orders, send_end, pipe_lock, opening) for n in (1, 2)]
    packing = mp.Process(name="Packer", target=packer, args=(receive_end, packed, ORDERS))
    for p in bakers + [packing]:
        p.start()

    for order in range(1, ORDERS + 1):
        orders.put(order)
    for _ in bakers:
        orders.put(STOP)

    finished = [packed.get() for _ in range(ORDERS)]  # drain before join
    for p in bakers + [packing]:
        p.join()

    with mp.Pool(processes=4) as pool:
        bill = dict(pool.map(price, sorted(finished)))
    log(f"bill per order: {bill}")
    log(f"total sales: {sum(bill.values())}")
    log("bakery closed (daemon radio stops automatically)")


if __name__ == "__main__":
    main()
