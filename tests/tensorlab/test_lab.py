import math
from pathlib import Path

import pytest
import torch

from src.tensorlab.lab import (DTYPES, allocate, benchmark, broadcast_shape, compare_views,
                               devices, inspect_tensor, logical_memory, operation, precision_lab)


@pytest.mark.parametrize("left,right,result", [
    ((), (), ()), ((), (2, 3), (2, 3)), ((2, 3), (3,), (2, 3)),
    ((1, 3), (2, 1), (2, 3)), ((2, 1, 4), (3, 4), (2, 3, 4)),
    ((0, 3), (1, 3), (0, 3)), ((1,), (0,), (0,)), ((2, 2), (2, 2), (2, 2)),
    ((3, 1), (1, 5), (3, 5)), ((3, 2, 1), (1,), (3, 2, 1)),
])
def test_broadcast(left, right, result):
    assert broadcast_shape(left, right) == result == tuple(torch.broadcast_shapes(left, right))


@pytest.mark.parametrize("left,right", [
    ((2, 3), (2,)), ((3,), (0,)), ((2, 2), (3, 2)),
    ((-1,), (1,)), ((True,), (1,)), ((1,) * 9, ()),
])
def test_incompatible_broadcast(left, right):
    with pytest.raises(ValueError):
        broadcast_shape(left, right)


@pytest.mark.parametrize("dtype", list(DTYPES))
def test_memory_and_allocation_dtype(dtype):
    tensor = allocate((2, 3), dtype)
    assert tensor.dtype == DTYPES[dtype]
    assert inspect_tensor(tensor)["logical_bytes"] == logical_memory((2, 3), dtype)


@pytest.mark.parametrize("shape,dtype,pattern,device", [
    ((1001, 1001), "float32", "zeros", "cpu"),
    ((2, 3), "unsupported", "zeros", "cpu"),
    ((2, 3), "float32", "unsupported", "cpu"),
    ((2, 3), "float32", "ones", "unsupported"),
    ((-5,), "float32", "sequence", "cpu"),
])
def test_invalid_allocations(shape, dtype, pattern, device):
    with pytest.raises(ValueError):
        allocate(shape, dtype, pattern, device)


@pytest.mark.parametrize("name,left,right,expected", [
    ("add", (2, 3), (3,), [[1, 2, 3], [4, 5, 6]]),
    ("multiply", (2, 3), (), [[0, 1, 2], [3, 4, 5]]),
    ("matmul", (2, 3), (3, 1), [[3], [12]]),
])
def test_operations(name, left, right, expected):
    assert operation(left, right, name).tolist() == expected


@pytest.mark.parametrize("name,left,right", [
    ("matmul", (3,), (3,)), ("matmul", (2, 3), (2, 5)),
    ("divide", (2,), (2,)), ("add", (1001, 1), (1, 1001)),
])
def test_invalid_operations(name, left, right):
    with pytest.raises(ValueError):
        operation(left, right, name)


def test_views_report_strides_and_storage():
    data = compare_views(allocate((2, 3), "float32"))
    assert data["transpose_shares_storage"]
    assert data["original"]["stride"] == [3, 1]
    assert data["transposed"]["stride"] == [1, 3]
    assert not data["transposed"]["contiguous"]
    assert data["contiguous"]["contiguous"]


def test_logical_bytes_differ_from_storage_for_slice():
    report = inspect_tensor(allocate((10,), "int64")[2:4])
    assert report["logical_bytes"] == 16 and report["storage_bytes"] == 80
    assert report["storage_offset"] == 2


def test_precision_results():
    assert [item["result"] for item in precision_lab()] == [0, 0, 1, 1]


def test_benchmark_runs_on_cpu():
    report = benchmark(100, 2)
    assert devices()["cpu"]
    assert [item["backend"] for item in report["results"]] == ["Python list", "NumPy", "PyTorch (cpu)"]
    assert all(len(item["samples_ms"]) == 2 and math.isfinite(item["median_ms"])
               for item in report["results"])


@pytest.mark.parametrize("size,repeats", [(0, 1), (1, 0), (1000001, 1), (1, 21)])
def test_benchmark_rejects_invalid_sizes(size, repeats):
    with pytest.raises(ValueError):
        benchmark(size, repeats)


def test_streamlit_computes_tensor_metadata():
    from streamlit.testing.v1 import AppTest

    file = Path(__file__).resolve().parents[2] / "apps/tensorlab/app.py"
    app = AppTest.from_file(file).run(timeout=20)
    app.button[0].click().run(timeout=20)
    assert not app.exception and '"transpose_shares_storage": true' in app.json[0].value
