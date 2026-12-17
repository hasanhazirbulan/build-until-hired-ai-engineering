"""Compose the sales dashboard report from stable query contracts."""

import csv
from io import StringIO
import json
from itertools import groupby

from .correlation import calculate_correlation
from .descriptive import summarize
from .hypothesis import welch_test
from .queries import customers_without_orders, get_monthly_sales, get_revenue_by_category, order_totals, top_customers


def build_report(connection, year=2025):
    orders = order_totals(connection)
    revenue = [order["revenue_cents"] for order in orders]
    groups = {region: [row["revenue_cents"] for row in rows]
              for region, rows in groupby(sorted(orders, key=lambda row: row["region"]),
                                          key=lambda row: row["region"])}
    region_names = sorted(groups)
    comparison = None
    if len(region_names) == 2 and all(len(group) >= 2 for group in groups.values()):
        comparison = {"regions": region_names,
                      **welch_test(*(groups[region] for region in region_names))}
    correlations = {
        method: calculate_correlation([order["units"] for order in orders], revenue, method)
        for method in ("pearson", "spearman")
    } if len(orders) >= 3 and len(set(revenue)) > 1 and len({order["units"] for order in orders}) > 1 else {}
    return dict(categories=get_revenue_by_category(connection), monthly=get_monthly_sales(connection, year),
                top_customers=top_customers(connection), customers_without_orders=customers_without_orders(connection),
                order_value=summarize(revenue) if revenue else None,
                correlations=correlations,
                regional_comparison=comparison)


def export_json(report):
    return json.dumps(report, indent=2, allow_nan=False)


def export_monthly_csv(report):
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=["month", "revenue_cents", "orders",
                                                "change_cents", "change_pct"])
    writer.writeheader()
    writer.writerows(report["monthly"])
    return output.getvalue()
