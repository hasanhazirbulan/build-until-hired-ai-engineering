"""TuneLab Streamlit experiment workspace."""

import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st

from ai_engineering.tunelab.optimizer import Config, SPACES, list_studies, optimize
from src.modelbench.experiment import demo_data, read_csv

DB = Path(os.getenv("TUNELAB_DB", "tunelab.sqlite3"))


def main():
    st.set_page_config(page_title="TuneLab", layout="wide")
    st.title("TuneLab")
    st.write("Compare three hyperparameter searches on the same folds and resume interrupted studies.")
    upload = st.file_uploader("Binary-classification CSV · up to 5 MB", type=["csv"])
    try:
        frame = read_csv(upload.getvalue()) if upload else demo_data()
    except ValueError as error:
        st.error(str(error))
        return
    st.caption("Uploaded CSV" if upload else "Synthetic churn data · 1,000 rows")
    saved = list_studies(DB)
    ids = {row["id"]: row for row in saved}
    selected = st.selectbox("Saved study", [None, *ids], format_func=lambda key: (
        f"{key} · {'complete' if ids[key]['complete'] else 'in progress'}" if key else "New configuration"))
    previous = ids[selected]["manifest"]["config"] if selected else None
    if previous:
        config = Config(**previous)
        st.json(previous, expanded=False)
    else:
        first, second = st.columns(2)
        target = first.selectbox("Target", list(frame.columns), index=len(frame.columns)-1)
        labels = sorted(frame[target].dropna().astype(str).unique())
        positive = second.selectbox("Positive class", labels if len(labels) == 2 else [],
                                    index=int(not upload and len(labels) == 2))
        estimator = first.selectbox("Estimator", list(SPACES))
        budget = second.slider("Attempts per strategy", 1, 30, 30)
        folds = first.slider("Stratified folds", 2, 10, 5)
        prune = second.checkbox("Enable Optuna median pruning")
        config = Config(target, positive, estimator, budget, folds, prune=prune)
    chunk = st.number_input("Maximum new trials this run", min_value=1, max_value=90,
                            value=90, help="Use a smaller number to checkpoint and continue later.")
    if st.button("Run or resume", type="primary"):
        try:
            with st.spinner("Fitting training folds and saving each trial..."):
                st.session_state.report = optimize(frame, config, DB, resume_id=selected, max_new=chunk)
        except ValueError as error:
            st.error(str(error))
            return
    if "report" not in st.session_state:
        return
    report = st.session_state.report
    st.caption(f'Study {report["id"]} · {"complete" if report["complete"] else "checkpoint saved"}')
    summary = pd.DataFrame([
        dict(strategy=name, attempts=item["attempts"], duration_seconds=item["seconds"],
             best_f1=item["best"]["f1"] if item["best"] else None)
        for name, item in report["summaries"].items()
    ])
    st.dataframe(summary, hide_index=True)
    trials = pd.DataFrame([
        {"strategy": name, **{key: row[key] for key in ("number", "status", "f1", "duration_seconds", "error")},
         **{f"param_{key}": value for key, value in row["params"].items()}}
        for name, rows in report["trials"].items() for row in rows
    ])
    if not trials.empty:
        progress, inspection = st.tabs(["Optimization history", "Trial inspection"])
        with progress:
            successful = trials.dropna(subset=["f1"]).copy()
            if not successful.empty:
                successful["best_so_far"] = successful.groupby("strategy")["f1"].cummax()
                st.line_chart(successful, x="number", y="best_so_far", color="strategy")
                st.scatter_chart(successful, x="duration_seconds", y="f1", color="strategy")
                choices = [name for name in trials.columns if name.startswith("param_")]
                dimension = st.selectbox("Hyperparameter to inspect", choices)
                st.scatter_chart(successful.assign(setting=successful[dimension].astype(str)),
                                 x="setting", y="f1", color="strategy")
                if report["parameter_importance"]:
                    st.caption("Optuna fANOVA importance · exploratory")
                    st.bar_chart(pd.Series(report["parameter_importance"], name="Importance"))
        with inspection:
            st.dataframe(trials, hide_index=True)
        st.download_button("Download trials CSV", trials.to_csv(index=False), "tunelab-trials.csv", "text/csv")
    if report["holdout"]:
        st.subheader(f'Winner · {report["winner"]}')
        first, second = st.columns(2)
        first.metric("Baseline validation F1", f'{report["baseline"]:.3f}')
        second.metric("Winner holdout F1", f'{report["holdout"]["f1"]:.3f}')
        with st.expander("Holdout metrics"):
            st.json(report["holdout"])
    st.download_button("Download experiment JSON", json.dumps(report, indent=2, allow_nan=False),
                       "tunelab.json", "application/json")


if __name__ == "__main__":
    main()
