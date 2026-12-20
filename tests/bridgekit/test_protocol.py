"""Thirty scenarios over a real MCP subprocess, including negative requests."""
import asyncio
import json
import sys
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ProtocolTests(unittest.TestCase):
    def test_stdio_protocol(self):
        asyncio.run(self.scenarios())

    async def scenarios(self):
        root = Path(__file__).resolve().parents[2]
        params = StdioServerParameters(command=sys.executable,
                                       args=["-m", "ai_engineering.bridgekit.server"], cwd=root)
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                init = await session.initialize()
                with self.subTest(case="01 initialize"):
                    self.assertEqual(init.serverInfo.name, "BridgeKit")
                tools = (await session.list_tools()).tools
                with self.subTest(case="02 list tools"):
                    self.assertEqual({t.name for t in tools}, {"dataset_profile", "dataset_validate",
                                      "statistics", "sql_report", "document_search"})
                with self.subTest(case="03 read-only annotations"):
                    self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                with self.subTest(case="04 schemas"):
                    self.assertTrue(all(t.inputSchema and t.outputSchema for t in tools))
                resources = (await session.list_resources()).resources
                with self.subTest(case="05 resource discovery"):
                    self.assertEqual(len(resources), 3)
                prompts = (await session.list_prompts()).prompts
                with self.subTest(case="06 prompt discovery"):
                    self.assertEqual(len(prompts), 2)

                success = [
                    ("07 profile", "dataset_profile", {}, lambda d: d["row_count"] == 4),
                    ("08 missing data", "dataset_profile", {}, lambda d: d["columns"]["income"]["missing"] == 1),
                    ("09 valid data", "dataset_validate", {}, lambda d: d["valid"]),
                    ("10 invalid data", "dataset_validate", {"dataset": "customers-invalid"}, lambda d: not d["valid"]),
                    ("11 mean", "statistics", {"values": [1, 2, 3]}, lambda d: d["mean"] == 2),
                    ("12 variance", "statistics", {"values": [2, 2]}, lambda d: d["population_variance"] == 0),
                    ("13 SQL", "sql_report", {"report": "monthly_sales"}, lambda d: len(d["rows"]) == 12),
                    ("14 SQL limit", "sql_report", {"report": "top_customers", "limit": 2}, lambda d: len(d["rows"]) == 2),
                    ("15 SQL categories", "sql_report", {"report": "revenue_by_category"}, lambda d: len(d["rows"]) == 5),
                    ("16 evidence", "document_search", {"question": "How many days for eligible returns?"},
                     lambda d: d["citations"][0]["filename"] == "returns.txt" and "30 days" in d["answer"]),
                    ("17 abstention", "document_search", {"question": "Dinosaurs on Mars"},
                     lambda d: d["status"] == "insufficient_evidence"),
                ]
                for label, name, args, check in success:
                    with self.subTest(case=label):
                        result = await session.call_tool(name, args)
                        self.assertFalse(result.isError, result.content)
                        self.assertTrue(check(result.structuredContent), result.structuredContent)
                errors = [
                    ("18 unknown tool", "shell", {}),
                    ("19 traversal", "dataset_profile", {"dataset": "../secret"}),
                    ("20 absolute path", "dataset_validate", {"dataset": "/etc/passwd"}),
                    ("21 empty stats", "statistics", {"values": []}),
                    ("22 invalid types", "statistics", {"values": ["1"]}),
                    ("23 too many values", "statistics", {"values": [1] * 201}),
                    ("24 raw SQL", "sql_report", {"report": "DROP TABLE orders"}),
                    ("25 limit", "sql_report", {"report": "top_customers", "limit": 21}),
                    ("26 blank query", "document_search", {"question": " "}),
                    ("27 retrieval bound", "document_search", {"question": "returns", "k": 6}),
                ]
                for label, name, args in errors:
                    with self.subTest(case=label):
                        self.assertTrue((await session.call_tool(name, args)).isError)
                with self.subTest(case="28 dataset resource"):
                    result = await session.read_resource("bridgekit://catalog/datasets")
                    self.assertIn("customers", json.loads(result.contents[0].text)["datasets"])
                with self.subTest(case="29 schema resource"):
                    result = await session.read_resource("bridgekit://schemas/customers")
                    self.assertIn("churn", json.loads(result.contents[0].text)["columns"])
                with self.subTest(case="30 tool catalog"):
                    result = await session.read_resource("bridgekit://catalog/tools")
                    self.assertEqual(len(json.loads(result.contents[0].text)["agent_tools"]), 3)
                with self.subTest(case="31 inspection prompt"):
                    result = await session.get_prompt("inspect_dataset", {"dataset": "customers"})
                    self.assertIn("dataset_validate", result.messages[0].content.text)
                with self.subTest(case="32 evidence prompt"):
                    result = await session.get_prompt("answer_with_evidence", {"question": "returns?"})
                    self.assertIn("abstain", result.messages[0].content.text)
