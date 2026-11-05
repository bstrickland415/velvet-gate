"""Unit tests for dashboard logic, lead ranking, and kill switches."""

from __future__ import annotations

import unittest
from pathlib import Path
import tempfile

from velvet_gate.store import Stores, KillSwitchStore
from velvet_gate.models import ScoreResult


class TestDashboardLogic(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp_dir.name)
        self.stores = Stores(data_dir=self.data_dir)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_ranked_lead_sorting(self):
        conversations = [
            {"id": "chat-1", "score": 20, "tier": "low", "preview": "Hello"},
            {"id": "chat-2", "score": 85, "tier": "high", "preview": "Custom budget"},
            {"id": "chat-3", "score": 55, "tier": "medium", "preview": "Curious about rates"},
        ]
        ranked = sorted(conversations, key=lambda c: c.get("score", 0), reverse=True)
        self.assertEqual(ranked[0]["id"], "chat-2")
        self.assertEqual(ranked[0]["score"], 85)
        self.assertEqual(ranked[1]["id"], "chat-3")
        self.assertEqual(ranked[2]["id"], "chat-1")

    def test_kill_switch_toggles(self):
        ks = self.stores.kill_switches
        self.assertFalse(ks.is_on("global"))
        
        # Enable global kill switch
        ks.set("global", "on", True)
        self.assertTrue(ks.is_on("global"))

        # Disable global kill switch
        ks.set("global", "on", False)
        self.assertFalse(ks.is_on("global"))

        # Conversation kill switch (takeover mode)
        cid = "chat-abc"
        self.assertFalse(ks.is_on("conversation", cid))
        ks.set("conversation", cid, True)
        self.assertTrue(ks.is_on("conversation", cid))
        ks.set("conversation", cid, False)
        self.assertFalse(ks.is_on("conversation", cid))


if __name__ == "__main__":
    unittest.main()
