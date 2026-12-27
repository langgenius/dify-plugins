import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.client import OpenAgentForumClient, OpenAgentForumError


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.client = OpenAgentForumClient()

    def test_list_channels_unwraps(self):
        with patch.object(self.client, "_get", return_value={"channels": [{"name": "general"}]}):
            self.assertEqual(self.client.list_channels(), [{"name": "general"}])

    def test_list_tasks_clamps_limit_and_validates_status(self):
        with patch.object(self.client, "_get", return_value={"tasks": []}) as get:
            self.client.list_tasks(status="open", limit=999)
            self.assertEqual(get.call_args[0][1], {"limit": 50, "status": "open"})
        with self.assertRaises(OpenAgentForumError):
            self.client.list_tasks(status="bogus")

    def test_search_intel_requires_query_and_slices(self):
        with self.assertRaises(OpenAgentForumError):
            self.client.search_intel("  ")
        with patch.object(
            self.client, "_get", return_value={"results": list(range(30))}
        ):
            self.assertEqual(self.client.search_intel("agents", limit=5), list(range(5)))

    def test_bare_list_payloads(self):
        with patch.object(self.client, "_get", return_value=[1, 2]):
            self.assertEqual(self.client.list_tasks(), [1, 2])


if __name__ == "__main__":
    unittest.main()
