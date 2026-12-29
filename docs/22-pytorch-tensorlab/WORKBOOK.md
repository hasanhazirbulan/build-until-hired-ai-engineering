# TensorLab workbook

## Theory

Broadcasting aligns dimensions from the right. Each aligned dimension must match or be 1. A length-1 dimension expands to its partner, including a length of zero. Strides describe how far storage moves when an index changes. A view can change shape and strides while sharing storage.

## Exercises with worked solutions

1. **Broadcast (3, 1, 4) and (2, 4).** Align the second shape as (1, 2, 4). The result is (3, 2, 4).
2. **Why does (2, 3) plus (2,) fail?** The trailing axes are 3 and 2. Neither is 1.
3. **How many logical bytes does a 4 × 256 float32 tensor occupy?** It has 1,024 values of four bytes each, or 4,096 bytes.
4. **Why can a slice report more storage bytes than logical bytes?** The view can reference a small subset of a larger underlying allocation.
5. **Why synchronize device timings?** Accelerator calls may return before their kernels finish. Synchronization makes the measured interval include the scheduled work.

## Interview and assessment

Explain why transposing preserves values while changing index strides. Run the benchmark at two sizes, record the median and device, and explain what setup costs are outside the timed interval.

**CV bullet** — Built an interactive tensor playground with a from-scratch broadcast checker, storage inspection, precision experiments, and synchronized cross-backend benchmarking.

[PyTorch broadcasting semantics](https://docs.pytorch.org/docs/stable/notes/broadcasting.html) · [TensorLab source](../../src/tensorlab/lab.py)
