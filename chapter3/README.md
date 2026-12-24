# Chapter 3: Process-Based Parallelism

**Scenario:** A bakery where every worker is a separate process.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| Spawning and naming processes | `radio`, `mixer`, `packer` |
| Process subclass | `Baker` |
| Daemon and non-daemon processes | radio (daemon), all others |
| Killing a process | `mixer.terminate()` |
| Queue | `orders`, `packed` |
| Pipe | bakers to packer |
| Synchronising (Barrier, Lock) | `opening`, `pipe_lock` |
| Process pool | pricing with `mp.Pool` |

## How to run
```bash
python implementation.py
```

## Notes
Output order can vary between runs. The book's example of spawning a function from a separate module is not included, so that the chapter stays one file.
