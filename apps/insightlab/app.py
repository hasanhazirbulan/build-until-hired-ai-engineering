"""Run with python -m streamlit run apps/insightlab/app.py."""

from contextlib import closing

import pandas as pd
import streamlit as st

from src.statistical_analysis.hypothesis import conversion_test
from src.statistical_analysis.reporting import build_report, export_json, export_monthly_csv
from src.statistical_analysis.seed import demo_database


@st.cache_data
def get_report(year):
    with closing(demo_database()) as connection:
        return build_report(connection, year)


def revenue_chart(rows, axis):
    data = pd.DataFrame(rows).set_index(axis)
    return data["revenue_cents"].div(100).rename("Revenue (currency units)")


def main():
    st.set_page_config(page_title="InsightLab", layout="wide")
    st.title("InsightLab")
    st.write("Explore sales performance and test statistical assumptions on a synthetic retail dataset.")
    year = st.selectbox("Monthly sales year", [2025, 2024, 2026])
    report = get_report(year)
    first, second, third = st.columns(3)
    first.metric("Orders in dataset", report["order_value"]["count"])
    second.metric("Revenue in selected year", f'{sum(row["revenue_cents"] for row in report["monthly"]) / 100:,.2f}')
    third.metric("Customers without orders", len(report["customers_without_orders"]))

    sales, statistics, experiment = st.tabs(["Sales", "Statistics", "Conversion A/B test"])
    with sales:
        st.subheader(f"Monthly revenue in {year}")
        st.line_chart(revenue_chart(report["monthly"], "month"))
        st.dataframe(report["monthly"])
        st.subheader("Revenue by category · all orders")
        st.bar_chart(revenue_chart(report["categories"], "category"))
        st.subheader("Top customers · all orders")
        st.dataframe(report["top_customers"])
        with st.expander("Customers without orders"):
            st.dataframe(report["customers_without_orders"])

    with statistics:
        st.subheader("Order value summary · cents")
        st.json(report["order_value"])
        st.subheader("Correlation · units vs order value")
        method = st.selectbox("Correlation method", ["pearson", "spearman"])
        st.json(report["correlations"][method])
        st.subheader("Welch test · order values by region")
        st.json(report["regional_comparison"])
        st.caption("The Welch test treats orders as independent. Repeat customers can violate that assumption.")
    with experiment:
        left, right = st.columns(2)
        control_total = left.number_input("Control visitors", min_value=1, value=1000)
        control_success = left.number_input("Control conversions", min_value=0, value=100)
        variant_total = right.number_input("Variant visitors", min_value=1, value=1000)
        variant_success = right.number_input("Variant conversions", min_value=0, value=130)
        try:
            result = conversion_test(control_success, control_total, variant_success, variant_total)
        except ValueError as error:
            st.warning(str(error))
        else:
            st.metric("Absolute lift", f'{result["absolute_lift"] * 100:.2f} pp')
            st.metric("Two-sided p-value", f'{result["p_value"]:.4f}')
            st.write("Reject equal conversion rates at 5%." if result["reject_null"]
                     else "The sample does not establish a difference at 5%.")
    st.download_button("Download monthly sales CSV", export_monthly_csv(report), "monthly-sales.csv", "text/csv")
    st.download_button("Download JSON report", export_json(report), "insightlab-report.json", "application/json")


if __name__ == "__main__":
    main()
