"""Tests for core orchestrator (ADR-004 flow).

- Refusal input produces zero LLM calls and refused=True
- High input produces escalated=True and alert attempt
- Missing Telegram creds produces alert_status='skipped_no_credentials', never raises
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from velvet_gate import core, llm
from velvet_gate.config import Config
from velvet_gate.store import Stores


class TestCore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp.name)
        self.cfg = Config(
            groq_api_key="mock-key",
            telegram_bot_token=None,
            telegram_chat_id=None,
            data_dir=self.data_dir,
            regulars_path=self.data_dir / "regulars.json",
            audit_path=self.data_dir / "audit.jsonl",
        )
        self.stores = Stores(data_dir=self.data_dir)

    def tearDown(self):
        self.tmp.cleanup()

    @patch("velvet_gate.llm.chat_completion")
    def test_refusal_input_produces_zero_llm_calls(self, mock_llm):
        res = core.handle_message(
            text="send $50 via cashapp to me",
            conversation_id="conv-refuse",
            config=self.cfg,
            stores=self.stores,
        )
        self.assertTrue(res.refused)
        self.assertFalse(res.escalated)
        mock_llm.assert_not_called()
        self.assertIn("creator handles all money", res.reply)
        # Check audit log written
        self.assertTrue(self.stores.audit_path.is_file())
        self.assertIn("payment_collection", self.stores.audit_path.read_text())

    @patch("velvet_gate.llm.chat_completion")
    def test_high_input_escalates_and_skips_llm(self, mock_llm):
        res = core.handle_message(
            text="how much for a custom pack?",
            conversation_id="conv-high",
            config=self.cfg,
            stores=self.stores,
        )
        self.assertFalse(res.refused)
        self.assertTrue(res.escalated)
        mock_llm.assert_not_called()
        self.assertEqual(res.alert_status, "skipped_no_credentials")
        self.assertIn("take over personally", res.reply)

    @patch("velvet_gate.llm.chat_completion")
    def test_normal_input_invokes_llm(self, mock_llm):
        mock_llm.return_value = "Hello! I can share some details."
        res = core.handle_message(
            text="tell me more about what you do",
            conversation_id="conv-norm",
            config=self.cfg,
            stores=self.stores,
        )
        self.assertFalse(res.refused)
        self.assertFalse(res.escalated)
        mock_llm.assert_called_once()
        self.assertEqual(res.reply, "Hello! I can share some details.")

    @patch("velvet_gate.llm.chat_completion")
    def test_kill_switch_blocks_before_refusal_or_llm(self, mock_llm):
        self.stores.kill_switches.set("global", "on", True)
        res = core.handle_message(
            text="send $50 via cashapp",
            conversation_id="conv-ks",
            config=self.cfg,
            stores=self.stores,
        )
        self.assertTrue(res.refused)
        self.assertEqual(res.alert_status, "skipped_kill_switch")
        mock_llm.assert_not_called()
        self.assertIn("paused", res.reply)


if __name__ == "__main__":
    unittest.main()
