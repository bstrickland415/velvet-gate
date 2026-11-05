"""Tests for scoring (ADR-003).

- money language -> high
- low-intent -> floor 12
- returning user -> +10
- deterministic (same input -> same output)
"""

import unittest

from velvet_gate.models import Message
from velvet_gate.scoring import score_lead, score_message, tier_for_score


class TestScoring(unittest.TestCase):
    def test_money_language_is_high_tier(self):
        r = score_message("how much is it?")
        self.assertEqual(r.tier, "high")
        self.assertGreaterEqual(r.score, 70)
        self.assertIn("money_language", r.signals)
        self.assertEqual(r.action, "escalate")

    def test_low_intent_floors_at_12(self):
        r = score_message("free nudes please")
        self.assertEqual(r.tier, "low")
        self.assertEqual(r.score, 12)
        self.assertIn("low_intent", r.signals)
        self.assertEqual(r.action, "soft_close")

    def test_casual_opener_is_low(self):
        r = score_message("hey whats up")
        self.assertEqual(r.tier, "low")
        self.assertEqual(r.score, 25)

    def test_seriousness_is_medium(self):
        r = score_message("tell me more, when are you available?")
        self.assertEqual(r.tier, "medium")
        self.assertGreaterEqual(r.score, 40)
        self.assertIn("seriousness", r.signals)

    def test_returning_user_bonus_exact(self):
        base = score_message("tell me more")
        boosted = score_message("tell me more", is_returning_user=True)
        self.assertEqual(boosted.score, base.score + 10)
        self.assertIn("returning_user", boosted.signals)

    def test_returning_user_capped_at_100(self):
        r = score_message("how much for custom packs?", is_returning_user=True)
        self.assertLessEqual(r.score, 100)

    def test_determinism_same_input_same_output(self):
        inputs = [
            "how much is it?",
            "free nudes please",
            "just looking around",
            "tell me more about customs",
        ]
        for inp in inputs:
            r1 = score_message(inp)
            r2 = score_message(inp)
            self.assertEqual((r1.score, r1.tier, r1.signals, r1.action), (r2.score, r2.tier, r2.signals, r2.action))

    def test_tier_for_score(self):
        self.assertEqual(tier_for_score(0), "low")
        self.assertEqual(tier_for_score(39), "low")
        self.assertEqual(tier_for_score(40), "medium")
        self.assertEqual(tier_for_score(69), "medium")
        self.assertEqual(tier_for_score(70), "high")
        self.assertEqual(tier_for_score(100), "high")

    def test_score_lead_compat_wrapper(self):
        r = score_lead("how much?")
        self.assertEqual(r["tier"], "High")
        self.assertGreaterEqual(r["score"], 70)
        self.assertIn("money_language", r["signals"])


if __name__ == "__main__":
    unittest.main()
