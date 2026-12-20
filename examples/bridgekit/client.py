"""A genuine subprocess MCP client, not a direct function-call demonstration."""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def demo():
    root = Path(__file__).resolve().parents[2]
    params = StdioServerParameters(command=sys.executable,
                                   args=["-m", "ai_engineering.bridgekit.server"], cwd=root)
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = await session.list_tools()
            resources = await session.list_resources()
            prompts = await session.list_prompts()
            result = await session.call_tool("dataset_profile", {"dataset": "customers"})
            bad = await session.call_tool("dataset_profile", {"dataset": "../secret"})
            answer = await session.call_tool("document_search", {"question": "How many days for eligible returns?"})
            catalog = await session.read_resource("bridgekit://catalog/datasets")
            prompt = await session.get_prompt("inspect_dataset", {"dataset": "customers"})
            return {"tools": [t.name for t in tools.tools],
                    "resources": [str(r.uri) for r in resources.resources],
                    "prompts": [p.name for p in prompts.prompts],
                    "profile": result.structuredContent,
                    "unsafe_dataset_blocked": bool(bad.isError),
                    "answer": answer.structuredContent,
                    "catalog": json.loads(catalog.contents[0].text),
                    "prompt": prompt.messages[0].content.text}


if __name__ == "__main__":
    print(json.dumps(asyncio.run(demo()), indent=2))
