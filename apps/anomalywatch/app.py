"""Streamlit workspace for chronological anomaly detection."""

import json

import pandas as pd
import streamlit as st

from src.anomalywatch.studio import METHODS, demo_data, run
from src.modelbench.experiment import read_csv


def main():
    st.set_page_config(page_title="AnomalyWatch", layout="wide")
    st.title("AnomalyWatch")
    st.write("Fit anomaly detectors on past records, calibrate alert thresholds, and inspect later events.")
    upload = st.file_uploader("Upload CSV up to 5 MB", type=["csv"])
    scenario = st.selectbox("Synthetic scenario", ["Sensors", "Transactions", "Monitoring"],
                            disabled=upload is not None)
    try:
        frame = read_csv(upload.getvalue()) if upload else demo_data(scenario)
    except ValueError as error:
        st.error(str(error))
        return
    timestamp = st.selectbox("Timestamp", list(frame.columns))
    label = st.selectbox("Optional 0/1 ground truth", [None, *[c for c in frame if c != timestamp]],
                         index=0 if upload else len(frame.columns)-1)
    choices = [name for name in frame.select_dtypes(include="number") if name not in {timestamp, label}]
    features = st.multiselect("Numeric features", choices, default=choices[:5])
    methods = st.multiselect("Detectors", METHODS, default=["MAD", "Isolation Forest"])
    fraction = st.slider("Target validation alert fraction", .01, .25, .05, .01)
    if st.button("Run comparison", type="primary", disabled=not features or not methods):
        try:
            reports = [run(frame, timestamp, features, method, alert_fraction=fraction, label=label)
                       for method in methods]
            st.session_state.anomaly_results = (timestamp, reports)
        except ValueError as error:
            st.error(str(error))
            return
    if "anomaly_results" not in st.session_state:
        return
    timestamp, reports = st.session_state.anomaly_results
    st.dataframe(pd.DataFrame([dict(method=row["method"], alerts=row["alerts"], threshold=row["threshold"],
                                    **(row["metrics"] or {})) for row in reports]).drop(
        columns="confusion_matrix", errors="ignore"), hide_index=True)
    index = st.selectbox("Inspect detector", range(len(reports)), format_func=lambda i: reports[i]["method"])
    report = reports[index]
    results = report["assignments"]
    st.line_chart(results.assign(threshold=report["threshold"]), x=timestamp,
                  y=["anomalywatch_score", "threshold"])
    st.dataframe(results.loc[results["anomalywatch_alert"]], hide_index=True)
    st.download_button("Download results CSV", results.to_csv(index=False), "anomalywatch.csv", "text/csv")
    st.download_button("Download metrics JSON", json.dumps(
        {key: value for key, value in report.items() if key != "assignments"}, allow_nan=False, indent=2),
                       "anomalywatch.json", "application/json")


if __name__ == "__main__":
    main()
