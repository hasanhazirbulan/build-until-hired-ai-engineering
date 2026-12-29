# Recorded TensorLab run

The GIF renders outputs from TensorLab’s Python functions.

- Python 3.12.2, PyTorch 2.14.0, NumPy 2.3.5.
- Platform reported by Python is `macOS-27.0.1-arm64-arm-64bit`.
- Backend probe reported CPU available, CUDA unavailable, MPS unavailable. The timing below uses CPU only.
- Input is 100,000 seeded float32 values. Each backend ran 3 warmups and 7 timed samples after its result was checked.

| Backend | Median (ms) | Samples (ms) |
| --- | ---: | --- |
| Python list | 7.3992 | 6.5579, 7.8722, 7.3992, 7.4565, 7.3948, 7.4388, 7.3055 |
| NumPy | 0.0409 | 0.0595, 0.1004, 0.0409, 0.0459, 0.0268, 0.0249, 0.0245 |
| PyTorch (cpu) | 0.0957 | 0.0957, 0.0954, 0.1028, 0.1520, 0.0700, 0.0787, 0.1171 |

These are measurements from one local run. Threading, hardware, and competing workloads can change the order. The timings exclude input setup and transfers.

The broadcast result was `[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]`. The transposed view changed the strides from `[3, 1]` to `[1, 3]` and shared the original storage. Float16 and bfloat16 rounded away the increment in the cancellation case. Float32 and float64 returned the reference value of 1.
