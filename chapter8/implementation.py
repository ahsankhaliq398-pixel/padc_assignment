"""
Chapter 8 - Heterogeneous Computing (PyOpenCL, PyCUDA, Numba)
Scenario: a photo studio brightens and filters image data on whatever
hardware is available. A missing library or GPU is reported and skipped.
"""
import numpy as np

SIZE = 64
rng = np.random.default_rng(1)
image = rng.integers(0, 200, (SIZE, SIZE)).astype(np.float32)
light = np.full((SIZE, SIZE), 30, dtype=np.float32)
colour = rng.random((SIZE, SIZE)).astype(np.float32)  # filter matrix


def check(label, result, expected):
    ok = np.allclose(result, expected, rtol=1e-4)
    print(f"{label:<28}{'OK' if ok else 'MISMATCH'}")


def with_opencl():
    import pyopencl as cl
    import pyopencl.array as cl_array

    platform = cl.get_platforms()[0]
    device = platform.get_devices()[0]
    print(f"platform: {platform.name}\ndevice:   {device.name}, "
          f"{device.max_compute_units} compute units")
    context = cl.Context([device])
    queue = cl.CommandQueue(context)

    # vector sum with our own kernel
    program = cl.Program(context, """
    __kernel void brighten(__global const float *a, __global const float *b,
                           __global float *out) {
        int i = get_global_id(0);
        out[i] = a[i] + b[i];
    }""").build()
    mf = cl.mem_flags
    a = cl.Buffer(context, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=image)
    b = cl.Buffer(context, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=light)
    out = cl.Buffer(context, mf.WRITE_ONLY, image.nbytes)
    program.brighten(queue, (image.size,), None, a, b, out)
    result = np.empty_like(image)
    cl.enqueue_copy(queue, result, out)
    check("kernel vector sum", result, image + light)

    # the same operation as an element-wise expression on device arrays
    total = cl_array.to_device(queue, image) + cl_array.to_device(queue, light)
    check("element-wise sum", total.get(), image + light)


def with_cuda():
    import pycuda.driver as cuda
    import pycuda.autoinit  # noqa: F401  (creates the GPU context)
    from pycuda import gpuarray
    from pycuda.compiler import SourceModule

    device = cuda.Device(0)
    print(f"device: {device.name()}, {device.total_memory() // 1024**2} MB")

    # memory management: copy to the GPU, run a kernel, copy back
    module = SourceModule("""
    __global__ void brighten(float *a) {
        int i = blockIdx.x * blockDim.x + threadIdx.x;
        a[i] += 30.0f;
    }""")
    on_gpu = gpuarray.to_gpu(image.ravel())
    module.get_function("brighten")(on_gpu, block=(64, 1, 1), grid=(image.size // 64, 1))
    check("CUDA kernel", on_gpu.get(), (image + light).ravel())


def with_numba():
    from numba import guvectorize, njit, prange

    @guvectorize(["void(float32[:,:], float32[:,:], float32[:,:])"],
                 "(m,n),(n,p)->(m,p)")
    def matmul(a, b, out):
        for i in range(a.shape[0]):
            for j in range(b.shape[1]):
                out[i, j] = 0
                for k in range(a.shape[1]):
                    out[i, j] += a[i, k] * b[k, j]

    @njit(parallel=True)
    def total_brightness(values):
        total = 0.0
        for i in prange(values.size):
            total += values[i]
        return total

    check("guvectorize matrix filter", matmul(image, colour), image @ colour)
    check("parallel reduction", total_brightness(image.ravel()), image.sum(dtype=np.float64))


def main():
    for name, demo in (("PyOpenCL", with_opencl), ("PyCUDA", with_cuda), ("Numba", with_numba)):
        print(f"\n=== {name} ===")
        try:
            demo()
        except Exception as error:  # missing package, driver or device
            print(f"skipped: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
