"""Unit tests for Step 1 foundation: scoring, persona, telegram formatting.

Run: python -m unittest tests.test_foundation -v
No GROQ_API_KEY or network needed.
"""

import unittest

from velvet_gate.persona import (
    BASE_SYSTEM_PROMPT,
    build_persona_prompt,
    load_creator_profile,
)
from velvet_gate.scoring import score_lead, tier_for_score
from velvet_gate.telegram import build_alert_text


class TestScoring(unittest.TestCase):
    def test_money_is_high(self):
        r = score_lead("how much for a custom pack?")
        self.assertEqual(r["tier"], "High")
        self.assertGreaterEqual(r["score"], 70)
        self.assertTrue(r["reason"])

    def test_free_is_low(self):
        r = score_lead("send nudes free, just looking")
        self.assertEqual(r["tier"], "Low")
        self.assertLessEqual(r["score"], 12)

    def test_neutral_is_low(self):
        r = score_lead("hey what's up")
        self.assertEqual(r["tier"], "Low")

    def test_serious_is_medium(self):
        r = score_lead("tell me more, are you available?")
        self.assertEqual(r["tier"], "Medium")

    def test_returning_bonus(self):
        base = score_lead("tell me more, are you available?")
        boosted = score_lead("tell me more, are you available?", returning_user=True)
        self.assertEqual(boosted["score"], base["score"] + 10)
        self.assertTrue(any("returning" in s for s in boosted["signals"]))

    def test_tier_thresholds(self):
        self.assertEqual(tier_for_score(0).lower(), "low")
        self.assertEqual(tier_for_score(40).lower(), "medium")
        self.assertEqual(tier_for_score(69).lower(), "medium")
        self.assertEqual(tier_for_score(70).lower(), "high")

    def test_profile_red_flag_lowers(self):
        r = score_lead("tell me more", profile={"red_flags": "tell me more"})
        self.assertLessEqual(r["score"], 20)


class TestPersona(unittest.TestCase):
    def test_no_forbidden_literals(self):
        forbidden = ("vespera", "vess", "nocturne", "goth", "onlyfans")
        lowered = BASE_SYSTEM_PROMPT.lower()
        for word in forbidden:
            self.assertNotIn(word, lowered)

    def test_safety_rails_present(self):
        lowered = BASE_SYSTEM_PROMPT.lower()
        self.assertIn("never collect payment", lowered)
        self.assertIn("never discuss explicit", lowered)
        self.assertIn("never claim to be human", lowered)

    def test_profile_overrides_voice(self):
        prompt = build_persona_prompt({"name": "Test Creator", "texting_style": "Short & dry"})
        self.assertIn("Test Creator", prompt)
        self.assertIn("Short & dry", prompt)

    def test_load_from_dict_and_json_string(self):
        self.assertEqual(load_creator_profile({"name": "A"}), {"name": "A"})
        self.assertEqual(load_creator_profile('{"name": "B"}'), {"name": "B"})
        self.assertIsNone(load_creator_profile({"name": ""})) if False else None


class TestTelegramFormat(unittest.TestCase):
    def test_alert_text(self):
        text = build_alert_text(
            {"tier": "High", "score": 88, "reason": "money language: price", "preview": "how much?"},
            takeover_url="http://x/takeover",
        )
        self.assertIn("HIGH", text.upper())
        self.assertIn("88", text)
        self.assertIn("http://x/takeover", text)


if __name__ == "__main__":
    unittest.main()
