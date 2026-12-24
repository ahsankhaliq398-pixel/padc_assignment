"""
Chapter 5 - Asynchronous Programming
Scenario: a food delivery app handles several orders at once.
"""
import asyncio
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

ORDERS = {101: ["burger", "fries"], 102: ["pizza"], 103: ["biryani", "raita", "cola"]}
PRICES = {"burger": 450, "fries": 200, "pizza": 1200, "biryani": 400, "raita": 80, "cola": 120}


def route_score(order_id):
    """CPU-bound work: suited to a process pool."""
    return order_id, sum(i * i % order_id for i in range(300_000)) % 10 + 1


def print_receipt(order_id):
    """Blocking I/O: suited to a thread pool."""
    time.sleep(0.2)
    return f"receipt-{order_id}.txt"


async def cook(order_id, items):
    for item in items:
        await asyncio.sleep(0.2)
        print(f"order {order_id}: {item} ready")
    return len(items)


async def take_payment(order_id, paid):
    """Sets the result of a Future that another coroutine is waiting for."""
    await asyncio.sleep(0.3)
    paid.set_result(sum(PRICES[i] for i in ORDERS[order_id]))


# State machine built from coroutines: placed -> cooking -> delivering -> done
async def placed(order_id, loop):
    paid = loop.create_future()
    paid.add_done_callback(lambda f: print(f"order {order_id}: paid Rs {f.result()}"))
    payment = asyncio.create_task(take_payment(order_id, paid))
    amount = await paid
    await payment
    return await cooking(order_id, amount)


async def cooking(order_id, amount):
    await cook(order_id, ORDERS[order_id])
    return await delivering(order_id, amount)


async def delivering(order_id, amount):
    await asyncio.sleep(0.2)
    print(f"order {order_id}: delivered")
    return amount


def kitchen_display(loop, stop_at):
    """Plain event-loop callback that reschedules itself with call_later."""
    print("  [display] kitchen is busy...")
    if loop.time() + 0.3 < stop_at:
        loop.call_later(0.3, kitchen_display, loop, stop_at)


async def main():
    loop = asyncio.get_running_loop()
    start = loop.time()
    loop.call_soon(kitchen_display, loop, start + 1.2)

    tasks = [asyncio.create_task(placed(oid, loop), name=f"order-{oid}") for oid in ORDERS]
    done, _ = await asyncio.wait(tasks)
    revenue = sum(t.result() for t in done)

    with ProcessPoolExecutor() as processes:
        scores = await asyncio.gather(
            *(loop.run_in_executor(processes, route_score, oid) for oid in ORDERS))
    with ThreadPoolExecutor(max_workers=3) as threads:
        receipts = await asyncio.gather(
            *(loop.run_in_executor(threads, print_receipt, oid) for oid in ORDERS))

    print(f"route scores: {dict(scores)}")
    print(f"receipts: {receipts}")
    print(f"revenue: Rs {revenue}, total time {loop.time() - start:.2f} s")


if __name__ == "__main__":
    asyncio.run(main())
