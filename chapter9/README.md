# Chapter 9: Debugging and Testing

**Scenario:** A ticket booking counter that we test and debug.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| `pdb` breakpoints | `--pdb` |
| Post-mortem debugging | `post_mortem_demo()` |
| Remote debugging (`rpdb`) | `--rpdb` |
| Debugging threads | named `Customer` threads |
| `unittest`: assertions and exceptions | `CounterTests` |
| Nose-style tests | `test_nose_style.py` |
| Timing | around `rush()` |

## How to run
```bash
python implementation.py
python implementation.py --pdb
pip install rpdb && python implementation.py --rpdb
pip install pytest && pytest test_nose_style.py
```

## Notes
`nose` is no longer maintained, so `pytest` runs those tests. Winpdb Reborn is a graphical tool and is not included. **The `--rpdb` option has not been run.**
