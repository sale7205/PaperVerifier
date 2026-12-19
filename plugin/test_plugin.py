import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from checks import SAMPLE, SECOND, benchmark
from engine import TOOLS


def test_benchmark():
    assert benchmark()


def test_stdio():
    async def exercise():
        root = Path(__file__).resolve().parent
        config = StdioServerParameters(
            command="sh", args=["run.sh", "serve"], cwd=str(root)
        )
        async with stdio_client(config) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                assert {t.name for t in (await session.list_tools()).tools} == {
                    t.__name__ for t in TOOLS
                }
                for i, tool in enumerate(TOOLS):
                    args = SAMPLE if not i else SECOND
                    response = await session.call_tool(tool.__name__, args)
                    assert not response.isError and response.structuredContent == tool(
                        **args
                    )

    asyncio.run(exercise())
