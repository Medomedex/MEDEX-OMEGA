import json
import unittest

from medex_engineering.mcp_runtime import (
    MCP_TOOLS,
    MCP_NAMES,
    dispatch_mcp
)


class Session:

    def __init__(self):

        self.mcp_servers = [{
            "name": "apps",
            "url": "http://127.0.0.1:8000/mcp/"
        }]

    def time_left(self):
        return 600


class Client:

    def __init__(self, session, url, **kwargs):
        self.url = url

    async def initialize(self):
        return {}

    async def list_tools(self):

        return [{
            "name": "read_document",
            "description": "Read document",
            "inputSchema": {
                "type": "object"
            }
        }]

    async def call_tool(self, name, arguments):

        return {
            "content": [{
                "type": "text",
                "text": "Document result"
            }],
            "isError": False
        }


class RuntimeTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.session = Session()

    async def call(self, name, args):

        return json.loads(await dispatch_mcp(
            self.session,
            name,
            args,
            Client
        ))

    async def test_definitions(self):

        self.assertEqual(len(MCP_TOOLS), 4)
        self.assertEqual(len(MCP_NAMES), 4)

    async def test_discovery(self):

        result = await self.call(
            "mcp_discover", {}
        )

        self.assertTrue(result["success"])
        self.assertEqual(
            result["servers"][0]["server"],
            "apps"
        )

    async def test_search(self):

        result = await self.call(
            "mcp_search",
            {"query": "document", "limit": 10}
        )

        self.assertTrue(result["success"])
        self.assertEqual(
            result["tools"][0]["name"],
            "read_document"
        )

    async def test_schema(self):

        result = await self.call(
            "mcp_schema",
            {
                "server": "apps",
                "name": "read_document"
            }
        )

        self.assertTrue(result["success"])

    async def test_execution(self):

        result = await self.call(
            "mcp_execute",
            {
                "server": "apps",
                "name": "read_document",
                "arguments": {}
            }
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["result"]["content"][0]["text"],
            "Document result"
        )

    async def test_unknown_server(self):

        result = await self.call(
            "mcp_execute",
            {
                "server": "external",
                "name": "read_document",
                "arguments": {}
            }
        )

        self.assertFalse(result["success"])

    async def test_unknown_operation(self):

        result = await self.call(
            "unknown", {}
        )

        self.assertFalse(result["success"])

    async def test_invalid_arguments(self):

        result = await self.call(
            "mcp_execute",
            {
                "server": "apps",
                "name": "read_document",
                "arguments": []
            }
        )

        self.assertFalse(result["success"])

    async def test_session_isolation(self):

        await self.call("mcp_discover", {})

        other = Session()

        await dispatch_mcp(
            other,
            "mcp_discover",
            {},
            Client
        )

        self.assertIsNot(
            self.session._medex_mcp,
            other._medex_mcp
        )

    async def test_deadline(self):

        self.session.time_left = lambda: 1

        result = await self.call(
            "mcp_discover", {}
        )

        self.assertFalse(result["success"])
