"""Launch from the repository root with Streamlit."""

import pandas as pd
import streamlit as st

from src.modelbench.experiment import MODELS, demo_data, export_csv, export_json, read_csv, run_experiment


def main():
    st.set_page_config(page_title="ModelBench", layout="wide")
    st.title("ModelBench")
    st.write("Compare binary classifiers with cross-validation and inspect the selected model on a held-out split.")
    if "experiments" not in st.session_state:
        st.session_state.experiments = []
    upload = st.file_uploader("Dataset · CSV up to 5 MB", type=["csv"])
    try:
        frame = read_csv(upload.getvalue()) if upload else demo_data()
    except ValueError as error:
        st.error(str(error))
        return
    if not upload:
        st.caption("Using the 1,000-row synthetic churn dataset.")
    st.dataframe(frame.head(8), hide_index=True)
    columns = frame.columns.tolist()
    left, right = st.columns(2)
    target = left.selectbox("Target column", columns, index=len(columns)-1)
    labels = sorted(frame[target].dropna().astype(str).unique()) if target else []
    positive = right.selectbox("Positive label", labels if len(labels) == 2 else [])
    excluded = st.multiselect("Exclude features", [name for name in columns if name != target])
    models = st.multiselect("Models", list(MODELS), default=list(MODELS))
    left, right = st.columns(2)
    fraction = left.slider("Holdout fraction", 0.1, 0.4, 0.2, 0.05)
    folds = right.slider("Stratified folds", 2, 10, 5)
    if len(labels) != 2:
        st.info("Select a target with exactly two classes.")
    if st.button("Run experiment", type="primary", disabled=len(labels) != 2 or not models):
        try:
            with st.spinner("Fitting cross-validation folds..."):
                report = run_experiment(frame, target, positive, models, excluded=excluded,
                                        test_size=fraction, folds=folds)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state.experiments = [report, *st.session_state.experiments][:10]
    if not st.session_state.experiments:
        return
    index = st.selectbox(
        "Experiment history", range(len(st.session_state.experiments)),
        format_func=lambda i: f"{'Latest' if i == 0 else f'Previous {i}'} · "
                              f"{st.session_state.experiments[i]['winner']}",
    )
    report = st.session_state.experiments[index]
    comparison, holdout, curves = st.tabs(["Model comparison", "Winner holdout", "Threshold analysis"])
    with comparison:
        table = pd.DataFrame(report["comparison"])
        st.bar_chart(table.set_index("model")[["f1", "roc_auc"]])
        st.dataframe(table, hide_index=True)
    with holdout:
        st.subheader(report["winner"])
        for slot, key in zip(st.columns(3), ["f1", "roc_auc", "recall"]):
            slot.metric(key.replace("_", " ").upper(), f'{report["holdout"][key]:.3f}')
        labels = [report["metadata"]["negative"], report["metadata"]["positive"]]
        matrix = pd.DataFrame(report["holdout"]["confusion_matrix"],
                              index=[f"Actual {label}" for label in labels],
                              columns=[f"Predicted {label}" for label in labels])
        st.dataframe(matrix)
        st.line_chart(pd.DataFrame(report["holdout"]["roc"]), x="fpr", y="tpr")
    with curves:
        st.write(f'Out-of-fold threshold selected by F1 · {report["threshold"]:.2f}')
        st.line_chart(pd.DataFrame(report["oof_thresholds"]), x="threshold", y=["precision", "recall", "f1"])
    left, right = st.columns(2)
    left.download_button("Download JSON report", export_json(report), "modelbench.json", "application/json")
    right.download_button("Download CV comparison CSV", export_csv(report), "modelbench.csv", "text/csv")


if __name__ == "__main__":
    main()
