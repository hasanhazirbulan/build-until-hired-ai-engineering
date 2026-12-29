"""Interactive tensor workspace."""

import json

import pandas as pd
import streamlit as st

from src.tensorlab.lab import DTYPES, allocate, benchmark, compare_views, devices, inspect_tensor, operation, precision_lab


def parse_shape(text):
    return tuple(int(part.strip()) for part in text.split(",")) if text.strip() else ()


def main():
    st.set_page_config(page_title="TensorLab", layout="wide")
    st.title("TensorLab")
    st.write("Explore tensor shapes, storage, precision, and runtime.")
    device = st.selectbox("PyTorch device", [name for name, available in devices().items() if available])
    factory, arithmetic, precision, timing = st.tabs(["Tensor and views", "Operations", "Precision", "Benchmark"])
    with factory:
        shape = st.text_input("Shape", "2,3")
        dtype = st.selectbox("Dtype", list(DTYPES), index=2)
        pattern = st.selectbox("Values", ["sequence", "zeros", "ones"])
        if st.button("Inspect tensor"):
            try:
                tensor = allocate(parse_shape(shape), dtype, pattern, device)
                report = compare_views(tensor) if tensor.ndim >= 2 else inspect_tensor(tensor)
                st.json(report)
                st.write("First 24 logical values", tensor.flatten()[:24].tolist())
            except (ValueError, RuntimeError) as error:
                st.error(str(error))
    with arithmetic:
        first, second = st.columns(2)
        left = first.text_input("Left shape", "2,3")
        right = second.text_input("Right shape", "3")
        name = st.selectbox("Operation", ["add", "multiply", "matmul"])
        if st.button("Run operation"):
            try:
                result = operation(parse_shape(left), parse_shape(right), name, device=device)
                st.json(inspect_tensor(result))
                st.write("First 24 result values", result.flatten()[:24].tolist())
            except (ValueError, RuntimeError) as error:
                st.error(str(error))
    with precision:
        st.write("Evaluate (2048 + 1) − 2048 with a rounded intermediate. The reference value is 1.")
        st.dataframe(precision_lab(), hide_index=True)
    with timing:
        size = st.select_slider("Elements", options=[1000, 10000, 100000, 1000000], value=100000)
        repeats = st.number_input("Timed repeats", min_value=1, max_value=20, value=7)
        if st.button("Run benchmark", type="primary"):
            st.session_state.pop("tensorlab_benchmark", None)
            try:
                with st.spinner("Warming up and timing..."):
                    st.session_state.tensorlab_benchmark = benchmark(size, repeats, device)
            except (ValueError, RuntimeError, AssertionError) as error:
                st.error(str(error))
        if "tensorlab_benchmark" in st.session_state:
            report = st.session_state.tensorlab_benchmark
            table = pd.DataFrame(report["results"])
            st.bar_chart(table.set_index("backend")["median_ms"])
            st.dataframe(table, hide_index=True)
            st.json({key: value for key, value in report.items() if key != "results"}, expanded=False)
            st.download_button("Download benchmark JSON", json.dumps(report, indent=2),
                               "tensorlab-benchmark.json", "application/json")
            st.download_button("Download benchmark CSV", table.to_csv(index=False),
                               "tensorlab-benchmark.csv", "text/csv")


if __name__ == "__main__":
    main()
