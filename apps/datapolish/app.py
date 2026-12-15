"""Run with python -m streamlit run apps/datapolish/app.py."""

from pathlib import Path

import pandas as pd
import streamlit as st

from src.data_cleaning.pipeline import Rules, advise, clean, load_table, profile


def main():
    st.set_page_config(page_title="DataPolish", page_icon="🧹", layout="wide")
    st.title("DataPolish")
    st.write("Inspect spreadsheet issues, choose cleaning rules, and export a new CSV.")
    upload = st.file_uploader("Upload CSV or XLSX · 5 MB max", type=["csv", "xlsx"])
    demo = st.checkbox("Use the synthetic customer dataset", value=upload is None)
    if upload is None and not demo:
        return
    try:
        if demo:
            sample = Path(__file__).resolve().parents[2] / "data" / "datapolish_customers.csv"
            original = load_table(sample.name, sample.read_bytes())
        else:
            original = load_table(upload.name, upload.getvalue())
    except Exception as error:
        st.error(f"Could not read the dataset: {error}")
        return

    names = list(original.columns)
    initial = profile(original)
    for column, label, value in zip(st.columns(4),
                                    ["Rows", "Columns", "Missing cells", "Duplicate rows"],
                                    [initial["rows"], initial["columns"], initial["missing"], initial["duplicates"]]):
        column.metric(label, value)
    st.dataframe(original.head(30), use_container_width=True)

    st.subheader("Cleaning rules")
    normalize = st.multiselect("Trim and lowercase text", names)
    numbers = st.multiselect("Convert to numeric", [name for name in names if name not in normalize])
    dates = st.multiselect("Convert ISO dates to UTC", [name for name in names if name not in numbers and name not in normalize])
    missing_columns = st.multiselect("Handle missing values in", names)
    strategies, constants = {}, {}
    for name in missing_columns:
        options = ["drop", "mode", "forward", "constant"]
        if name in numbers:
            options += ["mean", "median"]
        strategies[name] = st.selectbox(f"Missing strategy · {name}", options)
        if strategies[name] == "constant":
            constants[name] = st.text_input(f"Fill value · {name}")
    duplicate = st.checkbox("Remove duplicate rows")
    columns = st.multiselect("Check potential outliers in", names)
    method = st.selectbox("Outlier method", ["iqr", "zscore"])
    action = st.radio("Outlier action", ["report", "drop"], horizontal=True)
    rules = Rules(tuple(normalize), {**dict.fromkeys(numbers, "number"), **dict.fromkeys(dates, "date")},
                  strategies, constants, duplicate, tuple(columns), method, action)
    try:
        before = profile(original, rules)
        st.subheader("Rule-based Cleaning Advisor")
        for suggestion in advise(before):
            st.write(suggestion)
        cleaned, report = clean(original, rules)
    except (ValueError, TypeError, OverflowError) as error:
        st.error(str(error))
        return

    st.subheader("Before and after")
    st.bar_chart(pd.DataFrame(
        {stage: {key: report[stage][key] for key in
                 ("completeness", "uniqueness", "validity", "quality_score")}
         for stage in ("before", "after")}
    ))
    st.dataframe(pd.DataFrame({stage: report[stage] for stage in ("before", "after")}))
    if report["changes"]:
        st.dataframe(pd.DataFrame(report["changes"]), use_container_width=True)
    st.dataframe(cleaned.head(30), use_container_width=True)
    st.download_button("Download cleaned CSV", cleaned.to_csv(index=False), "cleaned.csv", "text/csv")


if __name__ == "__main__":
    main()
