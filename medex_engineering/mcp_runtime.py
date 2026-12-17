"""Task-scoped MCP runtime for MEDEX OMEGA."""

import asyncio
import json

from .mcp_engine import MCPApplicationEngine


def definition(name, description, properties, required):

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False
            }
        }
    }


MCP_TOOLS = [

    definition(
        "mcp_discover",
        "Discover applications provided by the evaluator.",
        {},
        []
    ),

    definition(
        "mcp_search",
        "Search available application tools by keyword.",
        {
            "query": {"type": "string"},
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 50
            }
        },
        ["query", "limit"]
    ),

    definition(
        "mcp_schema",
        "Inspect the complete input schema of an MCP tool.",
        {
            "server": {"type": "string"},
            "name": {"type": "string"}
        },
        ["server", "name"]
    ),

    definition(
        "mcp_execute",
        "Execute a discovered task application tool. "
        "Inspect its schema before execution. "
        "Use only for authorized task deliverables.",
        {
            "server": {"type": "string"},
            "name": {"type": "string"},
            "arguments": {"type": "object"}
        },
        ["server", "name", "arguments"]
    )
]

MCP_NAMES = {
    tool["function"]["name"]
    for tool in MCP_TOOLS
}


async def dispatch_mcp(session, name, args, client_factory):

    try:

        if name not in MCP_NAMES:
            raise ValueError("Unknown MCP operation")

        if not isinstance(args, dict):
            raise ValueError("Invalid arguments")

        left = session.time_left()

        if left is not None and left <= 5:
            raise TimeoutError("Task deadline approaching")

        engine = getattr(session, "_medex_mcp", None)

        if engine is None:

            engine = MCPApplicationEngine(
                session,
                client_factory
            )

            session._medex_mcp = engine

        timeout = (
            120 if left is None
            else min(120, left - 2)
        )

        servers = await asyncio.wait_for(
            engine.discover(),
            timeout=timeout
        )

        if name == "mcp_discover":

            result = {
                "success": True,
                "servers": servers
            }

        elif name == "mcp_search":

            result = {
                "success": True,
                "tools": engine.search(
                    args["query"],
                    args["limit"]
                )
            }

        elif name == "mcp_schema":

            result = {
                "success": True,
                "schema": engine.schema(
                    args["server"],
                    args["name"]
                )
            }

        else:

            result = await engine.execute(
                args["server"],
                args["name"],
                args["arguments"]
            )

        return json.dumps(
            result,
            ensure_ascii=False,
            allow_nan=False
        )

    except asyncio.CancelledError:
        raise

    except Exception as exc:

        return json.dumps({
            "success": False,
            "error": type(exc).__name__,
            "message": str(exc)[:500]
        })
