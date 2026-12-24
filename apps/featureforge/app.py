"""Launch the FeatureForge feature engineering studio."""

import json

import altair as alt
import pandas as pd
import streamlit as st

from src.featureforge.studio import FeatureEngineering, SELECTORS, demo_data, run
from src.modelbench.experiment import read_csv


def main():
    st.set_page_config(page_title="FeatureForge", layout="wide")
    st.title("FeatureForge")
    st.write("Measure what engineered features contribute under the same validation protocol.")
    upload = st.file_uploader("Upload CSV up to 5 MB", type=["csv"])
    try:
        frame = read_csv(upload.getvalue()) if upload else demo_data()
    except ValueError as error:
        st.error(str(error))
        return
    if upload is None:
        st.caption("Using a synthetic conversion dataset with a spend-to-visits signal.")
    st.dataframe(frame.head(8), hide_index=True)
    target = st.selectbox("Binary target", frame.columns, index=len(frame.columns) - 1)
    labels = sorted(frame[target].dropna().astype(str).unique())
    positive = st.selectbox("Positive label", labels if len(labels) == 2 else [],
                            index=int(upload is None and len(labels) == 2))
    candidates = frame.drop(columns=target)
    numeric = st.multiselect("Numeric recipe columns", candidates.select_dtypes(include="number").columns,
                             default=["spend", "visits"] if upload is None else [])
    dates = st.multiselect("Date recipe columns", [column for column in candidates if column not in numeric],
                           default=["joined"] if upload is None else [])
    method = st.selectbox("Feature selector", SELECTORS)
    with st.expander("Inspect data and feature recipe"):
        try:
            preview = FeatureEngineering(tuple(numeric), tuple(dates)).transform(candidates)
        except ValueError as error:
            st.warning(str(error))
        else:
            derived = [column for column in preview if column not in candidates]
            if derived:
                st.dataframe(preview[derived].head(10), hide_index=True)
                distribution = st.selectbox("Inspect derived feature", derived)
                observed = preview[distribution].dropna()
                if not observed.empty:
                    counts = observed.value_counts(bins=10, sort=False).rename(index=str).rename("Rows")
                    st.bar_chart(counts)
            st.dataframe(preview.isna().sum().rename("Missing").to_frame())
            correlations = preview.select_dtypes(include="number").corr()
            if not correlations.empty:
                pairs = correlations.rename_axis("feature").reset_index().melt(
                    id_vars="feature", var_name="compared", value_name="correlation")
                heatmap = alt.Chart(pairs).mark_rect().encode(
                    x="feature:N", y="compared:N",
                    color=alt.Color("correlation:Q", scale=alt.Scale(domain=[-1, 1], scheme="redblue")),
                    tooltip=["feature", "compared", "correlation"])
                st.altair_chart(heatmap)
    if len(labels) != 2:
        st.info("Choose a target with exactly two labels.")
    if not st.button("Compare feature pipelines", type="primary", disabled=len(labels) != 2):
        return
    try:
        with st.spinner("Fitting feature pipelines inside the folds..."):
            report = run(frame, target, positive, numeric=numeric, dates=dates, method=method)
    except ValueError as error:
        st.error(str(error))
        return
    comparison = pd.DataFrame(report["comparison"])
    comparison["f1_delta_from_raw"] = comparison["cv_f1"] - comparison["cv_f1"].iloc[0]
    st.bar_chart(comparison.set_index("experiment")["cv_f1"])
    coefficients = pd.DataFrame(report["model_coefficients"]).nlargest(15, "absolute_coefficient")
    st.subheader("Largest model coefficients")
    st.bar_chart(coefficients.set_index("feature")["absolute_coefficient"])
    st.dataframe(comparison, hide_index=True)
    st.metric(f'{report["winner"]} holdout F1', f'{report["holdout"]["f1"]:.3f}')
    with st.expander("Feature lineage and final model inputs"):
        st.write("Generated feature columns")
        st.dataframe(pd.DataFrame({"Derived feature": report["derived_features"]}), hide_index=True)
        st.write("Features used by the winning pipeline")
        st.dataframe(pd.DataFrame({"Model input": report["final_features"]}), hide_index=True)
    st.download_button("Download comparison CSV", comparison.to_csv(index=False),
                       "featureforge-comparison.csv", "text/csv")
    st.download_button("Download comparison report", json.dumps(report, allow_nan=False, indent=2),
                       "featureforge.json", "application/json")


if __name__ == "__main__":
    main()
