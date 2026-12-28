"""Streamlit interface for local model explanations."""

import json

import pandas as pd
import streamlit as st

from src.explainml.studio import MODELS, demo_data, dependence, explain_row, importance, model_card, train, what_if
from src.modelbench.experiment import read_csv


def main():
    st.set_page_config(page_title="ExplainML", layout="wide")
    st.title("ExplainML")
    st.write("Compare global feature importance, explain individual predictions, and test bounded scenarios.")
    task = st.selectbox("Task", ["classification", "regression"])
    estimator = st.selectbox("Estimator", [name for name, (kind, _) in MODELS.items() if kind == task])
    upload = st.file_uploader("Upload CSV up to 5 MB", type=["csv"])
    frame, default_target, default_positive = demo_data(task)
    if upload:
        try:
            frame = read_csv(upload.getvalue())
        except ValueError as error:
            st.error(str(error))
            return
    target = st.selectbox("Target", list(frame.columns), index=len(frame.columns)-1)
    positive = default_positive
    if task == "classification":
        labels = sorted(frame[target].dropna().astype(str).unique())
        positive = st.selectbox("Positive class", labels if len(labels) == 2 else [],
                                index=int(len(labels) == 2 and default_positive == labels[-1]))
    if st.button("Train and explain", type="primary"):
        try:
            study = train(frame, target, estimator, positive)
            st.session_state.explain_study = study
            st.session_state.explain_importance = importance(study)
        except ValueError as error:
            st.error(str(error))
            return
    if "explain_study" not in st.session_state:
        return
    study = st.session_state.explain_study
    st.subheader(study.name)
    st.json(study.metrics, expanded=False)
    global_view, local, response, scenario = st.tabs(["Permutation importance", "SHAP", "PDP and ICE", "What-if"])
    with global_view:
        st.bar_chart(st.session_state.explain_importance.set_index("feature")["mean_drop"])
    with local:
        index = st.number_input("Held-out row", 0, len(study.holdout)-1, 0)
        if st.button("Compute SHAP"):
            result = explain_row(study, index)
            st.write(f'Base output {result["base"]:.3f} · prediction {result["prediction"]:.3f}')
            st.bar_chart(pd.Series(result["contributions"], name="SHAP contribution"))
    numeric = [name for name in study.train.select_dtypes(include="number")
               if study.train[name].nunique() >= 2]
    with response:
        if numeric:
            feature = st.selectbox("Numeric feature", numeric)
            curve = dependence(study, feature, sample_size=8)
            st.line_chart(curve, x="value")
    with scenario:
        available = [name for name in study.train if study.train[name].notna().any()]
        if available:
            feature = st.selectbox("Change a feature", available)
            observed = study.train[feature].dropna()
            if feature in study.train.select_dtypes(include="number"):
                low, high = float(observed.min()), float(observed.max())
                value = st.number_input("New value", min_value=low, max_value=high, value=float(observed.median()))
            else:
                value = st.selectbox("New category", sorted(set(observed)))
            result = what_if(study, index, {feature: value})
            st.json(result)
            st.caption("This scenario describes the fitted model's response to a change in its input.")
    st.download_button("Download model card", json.dumps(model_card(study), allow_nan=False, indent=2),
                       "explainml-model-card.json", "application/json")
    st.download_button("Download importance CSV", st.session_state.explain_importance.to_csv(index=False),
                       "explainml-importance.csv", "text/csv")


if __name__ == "__main__":
    main()
