"""Launch the PriceLens regression studio."""

import json

import pandas as pd
import streamlit as st

from src.modelbench.experiment import read_csv
from src.pricelens.studio import MODELS, demo_data, fit_experiment, predict


def main():
    st.set_page_config(page_title="PriceLens", layout="wide")
    st.title("PriceLens")
    st.write("Compare price regressors and evaluate calibrated prediction intervals.")
    upload = st.file_uploader("Upload CSV up to 5 MB", type=["csv"])
    try:
        frame = read_csv(upload.getvalue()) if upload else demo_data()
    except ValueError as error:
        st.error(str(error))
        return
    if upload is None:
        st.caption("Using 600 synthetic property records.")
    st.dataframe(frame.head(8), hide_index=True)
    target = st.selectbox("Numeric target", frame.columns, index=len(frame.columns) - 1)
    models = st.multiselect("Regressors", list(MODELS), default=list(MODELS))
    coverage = st.slider("Requested interval coverage", 0.75, 0.95, 0.90, step=0.05)
    if "price_history" not in st.session_state:
        st.session_state.price_history = []
    if st.button("Run experiment", type="primary", disabled=not models):
        try:
            with st.spinner("Comparing models and calibrating intervals..."):
                report, fitted = fit_experiment(frame, target, models, coverage=coverage)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state.price_history = [(report, fitted), *st.session_state.price_history][:5]
    if not st.session_state.price_history:
        return
    index = st.selectbox("Experiment history", range(len(st.session_state.price_history)),
                         format_func=lambda i: f"{i + 1} · {st.session_state.price_history[i][0]['winner']}")
    report, fitted = st.session_state.price_history[index]
    holdout = report["holdout"]
    st.subheader(report["winner"])
    for tile, label, key in zip(st.columns(3), ["Holdout MAE", "Holdout RMSE", "Observed coverage"],
                                ["mae", "rmse", "coverage"]):
        tile.metric(label, f'{holdout[key]:.1%}' if key == "coverage" else f'{holdout[key]:,.2f}')
    scores, residuals, intervals = st.tabs(["Model comparison", "Residuals", "Intervals"])
    table = pd.DataFrame(report["comparison"])
    rows = pd.DataFrame(holdout["rows"])
    with scores:
        st.bar_chart(table.set_index("model")["cv_mae"])
        st.dataframe(table, hide_index=True)
    with residuals:
        st.scatter_chart(rows, x="predicted", y="residual")
        st.scatter_chart(rows, x="predicted", y="actual")
        st.dataframe(pd.DataFrame(report["error_slices"]), hide_index=True)
    with intervals:
        st.dataframe(rows, hide_index=True)
    with st.expander("Estimate new prices"):
        st.caption("Expected features · " + ", ".join(fitted.feature_names_in_))
        with st.form("single_prediction"):
            values = {name: st.text_input(name, key=f"price-feature-{index}-{name}")
                      for name in fitted.feature_names_in_}
            if st.form_submit_button("Estimate price"):
                try:
                    result = predict(fitted, pd.DataFrame([values]).replace("", float("nan")),
                                     holdout["radius"])
                    st.dataframe(result, hide_index=True)
                except ValueError as error:
                    st.error(str(error))
        batch = st.file_uploader("Prediction CSV", type=["csv"], key="price-batch")
        if batch is not None:
            try:
                predictions = predict(fitted, read_csv(batch.getvalue()), holdout["radius"])
                st.dataframe(predictions.head(10), hide_index=True)
                st.download_button("Download batch predictions", predictions.to_csv(index=False),
                                   "pricelens-batch.csv", "text/csv")
            except ValueError as error:
                st.error(str(error))
    st.download_button("Download JSON report", json.dumps(report, allow_nan=False, indent=2),
                       "pricelens.json", "application/json")
    st.download_button("Download holdout predictions CSV", rows.to_csv(index=False),
                       "pricelens-predictions.csv", "text/csv")


if __name__ == "__main__":
    main()
