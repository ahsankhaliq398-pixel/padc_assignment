# Chapter 5: Asynchronous Programming

**Scenario:** A food delivery app handles several orders at once.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| `concurrent.futures` thread and process pools | receipts, route scores |
| Event loop | `kitchen_display()` with `call_soon` / `call_later` |
| Coroutines | `cook()`, `take_payment()` |
| State machine with coroutines | `placed` -> `cooking` -> `delivering` |
| Tasks | one task per order |
| Futures | `paid` future with a callback |

## How to run
```bash
python implementation.py
```

## Notes
The book uses `@asyncio.coroutine` and `yield from`, which were removed in Python 3.11. This code uses `async` / `await` instead.
