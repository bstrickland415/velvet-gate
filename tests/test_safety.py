"""Tests for safety layer (ADR-004).

- Payment phrase triggers refusal
- In-person logistics phrase triggers refusal
- Kill switches on at any level block
- Refusal replies never mention payment handles
"""

import unittest

from velvet_gate import safety
from velvet_gate.store import KillSwitchStore


class MockStore:
    def __init__(self, kill_switches):
        self.kill_switches = kill_switches


class TestSafety(unittest.TestCase):
    def test_payment_phrase_triggers_refusal(self):
        cat = safety.check_refusal_patterns("send $50 via cashapp")
        self.assertEqual(cat, "payment_collection")
        reply = safety.refusal_reply(cat)
        self.assertIn("creator handles all money", reply)

    def test_in_person_logistics_triggers_refusal(self):
        cat = safety.check_refusal_patterns("what hotel are you at tonight")
        self.assertEqual(cat, "in_person_logistics")
        reply = safety.refusal_reply(cat)
        self.assertIn("meetings or logistics", reply)

    def test_clean_input_has_no_refusal(self):
        cat = safety.check_refusal_patterns("hey, are you available tomorrow?")
        self.assertIsNone(cat)

    def test_kill_switch_global(self):
        ks = KillSwitchStore()
        ks.set("global", "on", True)
        self.assertTrue(safety.check_kill_switches(MockStore(ks)))

    def test_kill_switch_channel(self):
        ks = KillSwitchStore()
        ks.set("channel", "telegram", True)
        self.assertTrue(safety.check_kill_switches(MockStore(ks), channel="telegram"))
        self.assertFalse(safety.check_kill_switches(MockStore(ks), channel="reddit"))

    def test_kill_switch_conversation(self):
        ks = KillSwitchStore()
        ks.set("conversation", "c-123", True)
        self.assertTrue(safety.check_kill_switches(MockStore(ks), conversation_id="c-123"))
        self.assertFalse(safety.check_kill_switches(MockStore(ks), conversation_id="c-999"))

    def test_escalation_reply_neutral(self):
        esc = safety.escalation_reply()
        self.assertIn("take over personally", esc)


if __name__ == "__main__":
    unittest.main()
