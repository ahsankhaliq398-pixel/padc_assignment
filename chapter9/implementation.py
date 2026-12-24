"""
Chapter 9 - Debugging and Testing
Scenario: a ticket booking counter that we test and debug.

  python implementation.py            run the demo and all tests
  python implementation.py --pdb      stop inside a booking with pdb
  python implementation.py --rpdb     remote debugger on port 4444 (needs rpdb)
"""
import pdb
import sys
import threading
import time
import unittest


class SoldOut(Exception):
    pass


class Counter:
    def __init__(self, seats):
        self.seats = seats
        self.lock = threading.Lock()

    def book(self, amount=1, debug=False):
        if amount <= 0:
            raise ValueError("amount must be positive")
        with self.lock:
            if debug:
                pdb.set_trace()  # try: p amount, p self.seats, n, c
            if amount > self.seats:
                raise SoldOut(f"only {self.seats} seats left")
            time.sleep(0.01)
            self.seats -= amount
            return self.seats


class Customer(threading.Thread):
    """Named threads are easy to follow in a debugger."""

    def __init__(self, number, counter):
        super().__init__(name=f"Customer-{number}")
        self.counter = counter
        self.booked = False

    def run(self):
        try:
            self.counter.book()
            self.booked = True
        except SoldOut:
            pass


def rush(seats, people):
    counter = Counter(seats)
    customers = [Customer(i, counter) for i in range(people)]
    for c in customers:
        c.start()
    for c in customers:
        c.join()
    return sum(c.booked for c in customers), counter.seats


class CounterTests(unittest.TestCase):
    def setUp(self):
        self.counter = Counter(5)

    def test_booking_reduces_seats(self):
        self.assertEqual(self.counter.book(2), 3)

    def test_sold_out(self):
        with self.assertRaises(SoldOut):
            self.counter.book(6)

    def test_bad_amounts(self):
        for amount in (0, -1):
            with self.subTest(amount=amount):
                self.assertRaises(ValueError, self.counter.book, amount)

    def test_no_overselling(self):
        sold, left = rush(seats=5, people=20)
        self.assertEqual((sold, left), (5, 0))
        self.assertTrue(left >= 0)
        self.assertFalse(sold > 5)


def post_mortem_demo():
    """Inspect the frame where an exception happened (what pdb.post_mortem does)."""
    try:
        Counter(1).book(3)
    except SoldOut as error:
        traceback = error.__traceback__
        while traceback.tb_next:
            traceback = traceback.tb_next
        local = traceback.tb_frame.f_locals
        print(f"crashed in book(): amount={local['amount']}, seats={local['self'].seats}")
        print("for an interactive session call pdb.post_mortem(error.__traceback__)")


def main():
    if "--pdb" in sys.argv:
        Counter(5).book(1, debug=True)
        return
    if "--rpdb" in sys.argv:
        import rpdb
        rpdb.Rpdb(port=4444).set_trace()  # connect with: nc 127.0.0.1 4444
        Counter(5).book(1)
        return

    start = time.perf_counter()
    sold, left = rush(seats=5, people=8)
    print(f"sold {sold}, seats left {left}, took {time.perf_counter() - start:.3f} s")

    print("\n=== Post-mortem ===")
    post_mortem_demo()

    print("\n=== Unit tests ===")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CounterTests)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())


if __name__ == "__main__":
    main()
