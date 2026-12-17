"""Task-scoped MCP application discovery and execution."""

import asyncio
import json
import re

VERSION = "1.0.0"


class MCPApplicationEngine:

    def __init__(self, session, client_factory):

        self.session = session
        self.client_factory = client_factory
        self.clients = {}
        self.catalog = {}
        self.initialized = False
        self.lock = asyncio.Lock()

    async def discover(self):

        async with self.lock:

            if self.initialized:
                return self.servers()

            for server in self.session.mcp_servers:

                name = server.get("name")
                url = server.get("url")

                if not isinstance(name, str) or not name:
                    continue

                if not isinstance(url, str) or not url:
                    continue

                if name in self.clients:
                    continue

                client = self.client_factory(
                    self.session,
                    url,
                    client="medex-omega"
                )

                await client.initialize()

                tools = await client.list_tools()

                self.clients[name] = client

                for tool in tools:

                    tool_name = tool.get("name")

                    if not isinstance(tool_name, str):
                        continue

                    self.catalog[(name, tool_name)] = tool

            self.initialized = True

            return self.servers()

    def servers(self):

        return [
            {
                "server": name,
                "tools": sum(
                    1 for key in self.catalog
                    if key[0] == name
                )
            }
            for name in self.clients
        ]

    def search(self, query="", limit=20):

        if not isinstance(query, str):
            raise ValueError("Invalid query")

        limit = max(1, min(int(limit), 50))

        words = re.findall(
            r"\w+", query.lower()
        )

        matches = []

        for (server, name), tool in self.catalog.items():

            description = str(
                tool.get("description", "")
            )

            text = (
                server + " " + name + " " + description
            ).lower()

            score = sum(
                1 for word in words if word in text
            )

            if words and not score:
                continue

            matches.append((
                score,
                {
                    "server": server,
                    "name": name,
                    "description": description[:600]
                }
            ))

        matches.sort(
            key=lambda item: (
                -item[0],
                item[1]["server"],
                item[1]["name"]
            )
        )

        return [
            item[1] for item in matches[:limit]
        ]

    def schema(self, server, name):

        tool = self.catalog.get((server, name))

        if tool is None:
            raise ValueError("Unknown MCP tool")

        return {
            "server": server,
            "name": name,
            "description": tool.get("description", ""),
            "inputSchema": tool.get("inputSchema", {})
        }

    async def execute(self, server, name, arguments):

        if (server, name) not in self.catalog:
            raise ValueError("Unknown MCP tool")

        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be an object")

        json.dumps(arguments, allow_nan=False)

        left = self.session.time_left()

        if left is not None and left <= 5:
            raise TimeoutError("Task deadline approaching")

        timeout = 300 if left is None else min(300, left - 2)

        result = await asyncio.wait_for(
            self.clients[server].call_tool(
                name, arguments
            ),
            timeout=timeout
        )

        return {
            "success": not bool(result.get("isError")),
            "server": server,
            "tool": name,
            "result": result
        }
