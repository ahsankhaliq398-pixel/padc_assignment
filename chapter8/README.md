# Chapter 8: Heterogeneous Computing

**Scenario:** A photo studio brightens and filters image data on whatever hardware is available.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| PyOpenCL device information | platform and device printout |
| PyOpenCL kernel | vector sum |
| PyOpenCL element-wise operation | sum of device arrays |
| PyCUDA device, memory and kernel | `with_cuda()` |
| Numba `guvectorize` | matrix multiplication |
| Numba reduction | `prange` sum |

## How to run
```bash
pip install -r requirements.txt
python implementation.py
```

## Notes
A missing library or GPU is reported and skipped. **The PyCUDA part has not been run**, because there was no NVIDIA GPU; test it on one before relying on it. PyOpenCL was tested on a CPU device. The book's Numba CUDA reduction is replaced by a CPU parallel reduction.
