# Day 22 · TensorLab

Explore how PyTorch tensors behave before building a training loop. TensorLab is a local Streamlit playground for broadcasting, shape errors, views, numeric precision, and synchronized timing.

## Demo

![Recorded TensorLab run showing a broadcast result, tensor strides, precision loss, and runtime measurements](demo.gif)

The GIF replays outputs from actual tensor operations and a local benchmark. [Recorded environment and measurements](DEMO_RESULTS.md)

## What I built

- A tensor factory with eight dtypes, scalar and empty shapes, and CPU, CUDA, or MPS selection when the backend is available.
- A broadcasting shape checker implemented from scratch, elementwise addition and multiplication, and 2D matrix multiplication.
- A view inspector that displays shape, stride, storage offset, contiguity, and both logical and underlying storage bytes.
- A reproducible precision experiment and a benchmark with warmups, correctness checks, accelerator synchronization, and JSON and CSV exports.

## What changed from Day 21

| Day 21 · ExplainML | Day 22 · TensorLab |
| --- | --- |
| Inspect the behavior of fitted tabular models. | Inspect the tensor operations underneath future deep learning models. |
| Compare local and global explanations. | Compare shape, memory, precision, and execution time. |
| Export model cards and importance scores. | Export benchmark samples and their execution environment. |

## Run the project

From the repository root with Python 3.12:

```bash
python3 -m venv .venv-tensorlab
source .venv-tensorlab/bin/activate
python -m pip install -r requirements-tensorlab.txt
python -m streamlit run apps/tensorlab/app.py
```

1. Inspect a `2,3` tensor. Its transpose keeps the same storage and changes the strides.
2. Add `2,3` to `3`, then change the second shape to `2` to see the incompatible axis.
3. Compare the rounded intermediate in the Precision tab.
4. Benchmark `2x + 1` with 100,000 seeded inputs. Try another device if the device menu offers it.

For GPU-specific installation options, see the [PyTorch installation selector](https://pytorch.org/get-started/locally/).

## Architecture

```mermaid
flowchart LR
    UI["Streamlit controls"] --> Shape["Validate shapes and device"]
    Shape --> Ops["Allocate, execute, or inspect"]
    Ops --> Result["Show tensor and timing results"]
    Result --> Export["Export benchmark data"]
```

The benchmark uses the same seeded inputs for each backend. It excludes setup and device transfers and includes result allocation and Python dispatch. Device work is synchronized before and after each timed sample. Python lists use double-precision arithmetic on float32-derived values. NumPy and PyTorch operate on float32 arrays. Timings vary with input size, hardware, threading, and load.

Logical bytes describe the tensor's elements. Storage bytes describe the underlying allocation, which other views may share. This lab keeps MPS float64 and bfloat16 outside its supported dtype set so those exercises have consistent behavior across hosts.

## Test the project

```bash
python -m pytest tests/tensorlab -q
```

The suite tests broadcast compatibility, zero-length axes, allocation guards, matrix products, view strides, precision, CPU benchmarking, and the Streamlit interaction.

## What I would improve next

| Improvement | How I would verify it |
| --- | --- |
| Add reproducible benchmarks across input sizes. | Plot latency and throughput curves with a fixed thread budget. |
| Measure transfers separately. | Compare device-only timing with end-to-end timing on accelerator hosts. |
| Add an autograd inspection mode. | Verify gradients against finite differences and display retained activation memory. |

[Theory, worked exercises, and interview practice](WORKBOOK.md)
