"""Day 09 regression checks, also runnable with the existing unittest suite."""

import csv
import importlib.util
import io
import json
from pathlib import Path
import sqlite3
import unittest

from src.statistical_analysis.database import connect, initialize
from src.statistical_analysis.etl import load_records
from src.statistical_analysis.queries import (
    customers_without_orders, get_monthly_sales, get_revenue_by_category, top_customers,
)
from src.statistical_analysis.seed import demo_database, sample_records

HAS_STATS = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.connection = demo_database()
        self.addCleanup(self.connection.close)

    def test_seed_sizes(self):
        self.assertEqual([len(rows) for rows in sample_records().values()], [200, 50, 1000, 2500])

    def test_seed_is_deterministic(self):
        self.assertEqual(sample_records(), sample_records(42))

    def test_other_seed_changes_fixture(self):
        self.assertNotEqual(sample_records(), sample_records(10))

    def test_demo_is_read_only(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.connection.execute("DELETE FROM orders")

    def test_categories_reconcile_with_months(self):
        categories = get_revenue_by_category(self.connection)
        monthly = get_monthly_sales(self.connection)
        self.assertEqual(sum(row["revenue_cents"] for row in categories),
                         sum(row["revenue_cents"] for row in monthly))

    def test_category_is_bound_as_data(self):
        self.assertEqual(get_revenue_by_category(self.connection, "Books' OR 1=1 --"), [])
        self.assertEqual(get_revenue_by_category(self.connection, "Books")[0]["category"], "Books")

    def test_months_include_zero_sales(self):
        monthly = get_monthly_sales(self.connection, 2024)
        self.assertEqual(len(monthly), 12)
        self.assertTrue(all(row["orders"] == 0 and row["change_pct"] is None for row in monthly))

    def test_monthly_change(self):
        january, february, *_ = get_monthly_sales(self.connection)
        self.assertIsNone(january["change_cents"])
        self.assertEqual(february["change_cents"], february["revenue_cents"] - january["revenue_cents"])

    def test_top_customers_are_ordered(self):
        rows = top_customers(self.connection)
        self.assertEqual([row["row_number"] for row in rows], list(range(1, 6)))
        totals = [row["revenue_cents"] for row in rows]
        self.assertEqual(totals, sorted(totals, reverse=True))

    def test_limit_validation(self):
        with self.assertRaises(ValueError):
            top_customers(self.connection, -1)

    def test_left_join_finds_customer_without_orders(self):
        self.assertIn(200, {row["id"] for row in customers_without_orders(self.connection)})


class RelationalTests(unittest.TestCase):
    def setUp(self):
        self.connection = connect()
        self.addCleanup(self.connection.close)
        initialize(self.connection)
        self.records = {
            "customers": [(1, "Ada", "North"), (2, "Bo", "South")],
            "products": [(1, "Book", "Books", 999)],
            "orders": [(1, 1, "2025-01-01"), (2, 2, "2025-01-01")],
            "order_items": [(1, 1, 1, 1, 100), (2, 2, 1, 1, 100)],
        }

    def test_fk_violation_rolls_back_whole_batch(self):
        self.records["order_items"].append((3, 99, 1, 1, 100))
        with self.assertRaises(sqlite3.IntegrityError):
            load_records(self.connection, self.records)
        self.assertEqual(self.connection.execute("SELECT COUNT(*) FROM customers").fetchone()[0], 0)

    def test_quantity_constraint(self):
        self.records["order_items"][0] = (1, 1, 1, 0, 100)
        with self.assertRaises(sqlite3.IntegrityError):
            load_records(self.connection, self.records)

    def test_integer_cents_constraint(self):
        self.records["products"][0] = (1, "Book", "Books", 1.5)
        with self.assertRaises(sqlite3.IntegrityError):
            load_records(self.connection, self.records)

    def test_order_time_prices_and_tie_ranks(self):
        load_records(self.connection, self.records)
        self.assertEqual(get_revenue_by_category(self.connection)[0]["revenue_cents"], 200)
        rows = top_customers(self.connection)
        self.assertEqual([(row["revenue_rank"], row["row_number"]) for row in rows], [(1, 1), (1, 2)])


@unittest.skipUnless(HAS_STATS, "Install Day 09 statistical dependencies.")
class AnalysisTests(unittest.TestCase):
    def test_summary(self):
        from src.statistical_analysis.descriptive import summarize
        result = summarize([1, 2, 3])
        self.assertEqual((result["mean"], result["median"], result["sample_std"]), (2, 2, 1))

    def test_empty_and_nonfinite_input(self):
        from src.statistical_analysis.descriptive import summarize
        for values in ([], [float("nan")]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                summarize(values)

    def test_pearson(self):
        from src.statistical_analysis.correlation import calculate_correlation
        self.assertAlmostEqual(calculate_correlation([1, 2, 3], [2, 4, 6])["coefficient"], 1)

    def test_spearman(self):
        from src.statistical_analysis.correlation import calculate_correlation
        self.assertAlmostEqual(calculate_correlation([1, 2, 3], [100, 20, 1], "spearman")["coefficient"], -1)

    def test_constant_correlation_is_rejected(self):
        from src.statistical_analysis.correlation import calculate_correlation
        with self.assertRaises(ValueError):
            calculate_correlation([1, 1, 1], [1, 2, 3])

    def test_mismatched_correlation_inputs(self):
        from src.statistical_analysis.correlation import calculate_correlation
        with self.assertRaises(ValueError):
            calculate_correlation([1, 2, 3], [1, 2, 3, 4])

    def test_welch_test(self):
        from src.statistical_analysis.hypothesis import welch_test
        result = welch_test([1, 2, 3, 4], [11, 12, 13, 14])
        self.assertTrue(result["reject_null"])
        self.assertLess(result["confidence_interval"][1], 0)

    def test_conversion_equal_rates(self):
        from src.statistical_analysis.hypothesis import conversion_test
        self.assertEqual(conversion_test(100, 1000, 200, 2000)["p_value"], 1)

    def test_conversion_lift(self):
        from src.statistical_analysis.hypothesis import conversion_test
        result = conversion_test(100, 1000, 140, 1000)
        self.assertAlmostEqual(result["absolute_lift"], 0.04)
        self.assertTrue(result["reject_null"])

    def test_conversion_rejects_invalid_or_sparse_counts(self):
        from src.statistical_analysis.hypothesis import conversion_test
        for counts in ((11, 10, 1, 10), (1, 100, 0, 100), (1, 0, 2, 100)):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                conversion_test(*counts)

    def test_report_exports(self):
        from src.statistical_analysis.reporting import build_report, export_json, export_monthly_csv
        connection = demo_database()
        self.addCleanup(connection.close)
        report = build_report(connection)
        self.assertEqual(json.loads(export_json(report)), report)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(export_monthly_csv(report))))), 12)

    @unittest.skipUnless(importlib.util.find_spec("streamlit"), "Install Streamlit.")
    def test_dashboard_year_switch(self):
        from streamlit.testing.v1 import AppTest
        path = Path(__file__).resolve().parents[1] / "apps/insightlab/app.py"
        app = AppTest.from_file(path).run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "1000")
        app.selectbox[0].select(2024).run(timeout=20)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[1].value, "0.00")
