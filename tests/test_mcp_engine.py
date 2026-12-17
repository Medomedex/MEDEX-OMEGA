import unittest

from medex_engineering.mcp_engine import (
    MCPApplicationEngine
)


class FakeSession:

    mcp_servers = [
        {
            "name": "apps",
            "url": "http://127.0.0.1:8000/mcp/"
        }
    ]

    def time_left(self):
        return 600


class FakeClient:

    def __init__(self, session, url, **kwargs):
        self.url = url

    async def initialize(self):
        return {}

    async def list_tools(self):

        return [
            {
                "name": "create_document",
                "description": "Create a document",
                "inputSchema": {
                    "type": "object"
                }
            },
            {
                "name": "read_spreadsheet",
                "description": "Read spreadsheet cells",
                "inputSchema": {
                    "type": "object"
                }
            }
        ]

    async def call_tool(self, name, arguments):

        return {
            "content": [
                {
                    "type": "text",
                    "text": "OK"
                }
            ],
            "isError": False
        }


class MCPTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):

        self.engine = MCPApplicationEngine(
            FakeSession(),
            FakeClient
        )

        await self.engine.discover()

    async def test_discovery(self):

        self.assertEqual(
            len(self.engine.catalog), 2
        )

    async def test_search(self):

        result = self.engine.search("spreadsheet")

        self.assertEqual(
            result[0]["name"],
            "read_spreadsheet"
        )

    async def test_schema(self):

        result = self.engine.schema(
            "apps", "create_document"
        )

        self.assertEqual(
            result["inputSchema"]["type"],
            "object"
        )

    async def test_execute(self):

        result = await self.engine.execute(
            "apps",
            "create_document",
            {}
        )

        self.assertTrue(result["success"])

    async def test_unknown_server(self):

        with self.assertRaises(ValueError):

            await self.engine.execute(
                "external",
                "create_document",
                {}
            )

    async def test_unknown_tool(self):

        with self.assertRaises(ValueError):

            await self.engine.execute(
                "apps",
                "unknown_tool",
                {}
            )

    async def test_invalid_arguments(self):

        with self.assertRaises(ValueError):

            await self.engine.execute(
                "apps",
                "create_document",
                []
            )

    async def test_repeat_discovery(self):

        await self.engine.discover()

        self.assertEqual(
            len(self.engine.catalog), 2
        )

    async def test_empty_servers(self):

        session = FakeSession()
        session.mcp_servers = []

        engine = MCPApplicationEngine(
            session, FakeClient
        )

        self.assertEqual(
            await engine.discover(), []
        )

    async def test_deadline(self):

        self.engine.session.time_left = lambda: 1

        with self.assertRaises(TimeoutError):

            await self.engine.execute(
                "apps",
                "create_document",
                {}
            )
