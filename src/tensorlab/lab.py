"""Bounded tensor exercises and synchronized, reproducible timing."""

import math
import platform
from statistics import median
from time import perf_counter

import numpy as np
import torch

DTYPES = {name: getattr(torch, name) for name in (
    "float16", "bfloat16", "float32", "float64", "int64", "int32", "uint8", "bool")}
DTYPE_BYTES = dict(zip(DTYPES, (2, 2, 4, 8, 8, 4, 1, 1), strict=True))
MAX_ELEMENTS = 1_000_000


def dimensions(shape):
    shape = tuple(shape)
    if len(shape) > 8 or any(type(d) is not int or d < 0 for d in shape):
        raise ValueError("Use at most eight nonnegative integer dimensions.")
    return shape


def logical_memory(shape, dtype):
    if dtype not in DTYPES:
        raise ValueError("Choose a supported dtype.")
    return math.prod(dimensions(shape)) * DTYPE_BYTES[dtype]


def broadcast_shape(left, right):
    left, right = dimensions(left), dimensions(right)
    width = max(len(left), len(right))
    left, right = (1,) * (width-len(left)) + left, (1,) * (width-len(right)) + right
    result = []
    for index, (a, b) in enumerate(zip(left, right, strict=True)):
        if a == b or b == 1:
            result.append(a)
        elif a == 1:
            result.append(b)
        else:
            raise ValueError(f"Axis {index-width} cannot broadcast {a} with {b}.")
    return tuple(result)


def devices():
    return {"cpu": True, "cuda": torch.cuda.is_available(), "mps": torch.backends.mps.is_available()}


def allocate(shape, dtype, pattern="sequence", device="cpu"):
    shape = dimensions(shape)
    logical_memory(shape, dtype)
    if math.prod(shape) > MAX_ELEMENTS or any(axis > MAX_ELEMENTS for axis in shape):
        raise ValueError("The playground allocates at most one million elements.")
    if not devices().get(device):
        raise ValueError(f"Unavailable device: {device}")
    if device == "mps" and dtype in {"float64", "bfloat16"}:
        raise ValueError("This playground uses CPU or CUDA for float64 and bfloat16.")
    if pattern == "zeros":
        return torch.zeros(shape, dtype=DTYPES[dtype], device=device)
    if pattern == "ones":
        return torch.ones(shape, dtype=DTYPES[dtype], device=device)
    if pattern == "sequence":
        # Generate small bounded values in a common dtype to support bool and uint8.
        return (torch.arange(math.prod(shape), device=device, dtype=torch.int32) % 32).reshape(shape).to(DTYPES[dtype])
    raise ValueError("Choose sequence, zeros, or ones.")


def inspect_tensor(tensor):
    return dict(shape=list(tensor.shape), dtype=str(tensor.dtype).removeprefix("torch."),
                device=str(tensor.device), stride=list(tensor.stride()),
                contiguous=tensor.is_contiguous(), storage_offset=tensor.storage_offset(),
                logical_bytes=tensor.numel()*tensor.element_size(),
                storage_bytes=tensor.untyped_storage().nbytes())


def compare_views(tensor):
    if tensor.ndim < 2:
        raise ValueError("Use a tensor with at least two dimensions.")
    transposed = tensor.transpose(0, 1)
    contiguous = transposed.contiguous()
    shared = tensor.untyped_storage().data_ptr() == transposed.untyped_storage().data_ptr()
    return dict(original=inspect_tensor(tensor), transposed=inspect_tensor(transposed),
                contiguous=inspect_tensor(contiguous), transpose_shares_storage=shared)


def operation(left_shape, right_shape, name, *, device="cpu"):
    if name not in {"add", "multiply", "matmul"}:
        raise ValueError("Choose add, multiply, or matmul.")
    if name == "matmul":
        left, right = dimensions(left_shape), dimensions(right_shape)
        if len(left) != 2 or len(right) != 2 or left[1] != right[0]:
            raise ValueError("Matrix multiplication requires (m, k) and (k, n).")
        expected = (left[0], right[1])
    else:
        expected = broadcast_shape(left_shape, right_shape)
    if math.prod(expected) > MAX_ELEMENTS:
        raise ValueError("The result exceeds one million elements.")
    if name == "matmul" and math.prod(expected) * left[1] > 50_000_000:
        raise ValueError("The matrix product exceeds the playground compute limit.")
    a = allocate(left_shape, "float32", device=device)
    b = allocate(right_shape, "float32", "ones", device)
    return {"add": torch.add, "multiply": torch.mul, "matmul": torch.matmul}[name](a, b)


def precision_lab():
    reference = math.fsum([2048.0, 1.0, -2048.0])
    results = []
    for name in ("float16", "bfloat16", "float32", "float64"):
        values = torch.tensor([2048, 1, -2048], dtype=DTYPES[name])
        result = float(((values[0] + values[1]) + values[2]).item())
        results.append(dict(dtype=name, result=result, absolute_error=abs(reference-result)))
    return results


def synchronize(device):
    if device == "cuda":
        torch.cuda.synchronize()
    elif device == "mps":
        torch.mps.synchronize()


def benchmark(size=100_000, repeats=7, device="cpu"):
    if type(size) is not int or not 1 <= size <= MAX_ELEMENTS or type(repeats) is not int or not 1 <= repeats <= 20:
        raise ValueError("Use 1–1,000,000 elements and 1–20 repeats.")
    availability = devices()
    if not availability.get(device):
        raise ValueError(f"Unavailable device: {device}")
    values = np.random.default_rng(42).random(size, dtype=np.float32)
    plain = values.tolist()
    cpu = torch.from_numpy(values.copy())
    examples = [("Python list", lambda: [v*2+1 for v in plain], "cpu"),
                ("NumPy", lambda: values*2+1, "cpu"),
                ("PyTorch (cpu)", lambda: cpu*2+1, "cpu")]
    if device != "cpu":
        tensor = cpu.to(device)
        examples.append((f"PyTorch ({device})", lambda: tensor*2+1, device))
    results = []
    for name, calculate, location in examples:
        for _ in range(3):
            output = calculate()
        synchronize(location)
        actual = output.detach().cpu().numpy() if isinstance(output, torch.Tensor) else output
        np.testing.assert_allclose(actual, values*2+1, rtol=1e-6)
        timings = []
        for _ in range(repeats):
            synchronize(location)
            start = perf_counter()
            output = calculate()
            synchronize(location)
            timings.append((perf_counter()-start)*1000)
        results.append(dict(backend=name, median_ms=median(timings), samples_ms=timings))
    return dict(elements=size, repeats=repeats, warmups=3, available_devices=availability,
                python=platform.python_version(), platform=platform.platform(),
                torch=str(torch.__version__), numpy=np.__version__, results=results)
