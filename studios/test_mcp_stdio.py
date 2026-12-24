import io
import json
import unittest
from unittest.mock import patch

from studios.mcp_stdio import ProjectStore, run_stdio


class McpStdioTests(unittest.TestCase):
    def _serve(self, requests):
        stdin = io.StringIO("".join(json.dumps(item) + "\n" for item in requests))
        stdout = io.StringIO()
        toolset = [
            {"name": name, "description": name, "inputSchema": {"type": "object"}}
            for name in ("eval", "inspect", "tx", "export")
        ]
        with patch("sys.stdin", stdin), patch("sys.stdout", stdout):
            run_stdio(
                "test-studio", toolset, lambda name, args: {"tool": name, "args": args}, "test"
            )
        return [json.loads(line) for line in stdout.getvalue().splitlines()]

    def test_legacy_initialize_and_four_tool_catalog(self):
        messages = self._serve(
            [
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-11-25",
                        "capabilities": {},
                        "clientInfo": {"name": "test", "version": "1"},
                    },
                },
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            ]
        )
        self.assertEqual(messages[0]["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(
            [tool["name"] for tool in messages[1]["result"]["tools"]],
            ["eval", "inspect", "tx", "export"],
        )

    def test_modern_discovery_and_tool_call(self):
        messages = self._serve(
            [
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "server/discover",
                    "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}},
                },
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "eval",
                        "arguments": {"recipe": {}},
                        "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"},
                    },
                },
            ]
        )
        self.assertIn("2026-07-28", messages[0]["result"]["supportedVersions"])
        self.assertEqual(messages[1]["result"]["resultType"], "complete")
        self.assertEqual(json.loads(messages[1]["result"]["content"][0]["text"])["tool"], "eval")

    def test_transaction_handles_rollback(self):
        store = ProjectStore()
        project = store.set_recipe(None, {"v": 1})
        checkpoint = store.tx("checkpoint", project)["checkpoint_id"]
        store.set_recipe(project, {"v": 2})
        store.tx("rollback", project, checkpoint)
        self.assertEqual(store.recipe(project), {"v": 1})


if __name__ == "__main__":
    unittest.main()
