import json, sys
from engine import TOOLS, main


def serve():
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("PaperVerifier")
    for tool in TOOLS:
        server.add_tool(tool)
    server.run(transport="stdio")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["serve"]:
        serve()
    elif args == ["benchmark"]:
        from checks import benchmark

        print(json.dumps(benchmark(), indent=2, allow_nan=False))
    else:
        try:
            print(json.dumps(main(args), indent=2, allow_nan=False, default=str))
        except Exception as e:
            sys.exit(str(e))
