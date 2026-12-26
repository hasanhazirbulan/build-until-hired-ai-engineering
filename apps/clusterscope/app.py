"""Run from the repository root using Streamlit."""

import json

import pandas as pd
import plotly.express as px
import streamlit as st

from src.clusterscope.studio import FEATURES, METHODS, analyze, compute_rfm, synthetic_transactions
from src.modelbench.experiment import read_csv


@st.cache_data
def demo():
    return compute_rfm(synthetic_transactions())


def main():
    st.set_page_config(page_title="ClusterScope", layout="wide")
    st.title("ClusterScope")
    st.write("Explore unlabeled customer segments with shared preprocessing and inspect the results.")
    upload = st.file_uploader("CSV · up to 5 MB", type=["csv"])
    mode = st.radio("Input format", ["Customer features", "Transaction rows"], horizontal=True)
    try:
        if upload is None:
            frame = demo()
            st.caption("Using 2,500 synthetic customers aggregated from transaction rows.")
        else:
            frame = read_csv(upload.getvalue())
            if mode == "Transaction rows":
                frame = compute_rfm(frame)
    except (TypeError, ValueError) as error:
        st.error(str(error))
        return
    st.dataframe(frame.head(8), hide_index=True)
    numeric = list(frame.select_dtypes(include="number"))
    features = st.multiselect("Numeric features", numeric, default=list(FEATURES) if upload is None else numeric[:3])
    methods = st.multiselect("Algorithms", METHODS, default=["K-Means", "DBSCAN"])
    first, second, third = st.columns(3)
    k = first.slider("Cluster count", 2, 12, 4)
    eps = second.slider("DBSCAN epsilon", .05, 2.0, .5, .05)
    minimum = third.slider("DBSCAN minimum samples", 2, 30, 8)
    if st.button("Analyze segments", type="primary", disabled=len(features) < 2 or not methods):
        try:
            with st.spinner("Fitting clusters and checking stability..."):
                st.session_state.results = [
                    analyze(frame, features, method, k=k, eps=eps, min_samples=minimum)
                    for method in methods
                ]
        except ValueError as error:
            st.error(str(error))
            return
    if "results" not in st.session_state:
        return
    comparison = pd.DataFrame([dict(method=row["method"], **row["metrics"], stability_ari=row["stability_ari"])
                               for row in st.session_state.results])
    st.dataframe(comparison, hide_index=True)
    st.caption("Internal scores exclude DBSCAN noise. Compare scored row counts alongside the scores.")
    index = st.selectbox("Inspect algorithm", range(len(st.session_state.results)),
                         format_func=lambda i: st.session_state.results[i]["method"])
    report = st.session_state.results[index]
    assignments = report["assignments"]
    plot = assignments.assign(segment=assignments["clusterscope_cluster"].map(
        lambda label: "Noise" if label == -1 else f"Cluster {label}"))
    figure = px.scatter(plot, x="clusterscope_pc1", y="clusterscope_pc2", color="segment",
                        labels={"clusterscope_pc1": "Principal component 1",
                                "clusterscope_pc2": "Principal component 2"},
                        color_discrete_map={"Noise": "#8b929a"})
    st.plotly_chart(figure)
    st.subheader("Segment profiles · original units")
    st.dataframe(report["profiles"], hide_index=True)
    if report["diagnostics"]:
        st.json(report["diagnostics"], expanded=False)
    st.download_button("Download assignments CSV", assignments.to_csv(index=False),
                       "clusterscope-assignments.csv", "text/csv")
    st.download_button("Download profiles CSV", report["profiles"].to_csv(index=False),
                       "clusterscope-profiles.csv", "text/csv")
    st.download_button("Download metrics JSON", json.dumps(
        {key: value for key, value in report.items() if key not in {"assignments", "profiles"}},
        allow_nan=False, indent=2), "clusterscope-metrics.json", "application/json")


if __name__ == "__main__":
    main()
