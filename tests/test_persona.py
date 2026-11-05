"""Tests for persona layer (ADR-002).

- Zero forbidden literals in DEFAULT_SYSTEM_PROMPT
- Profile loading (valid/missing/invalid)
- Profile overrides default voice
"""

import unittest

from velvet_gate.persona import (
    DEFAULT_SYSTEM_PROMPT,
    build_messages,
    build_system_prompt,
    load_profile,
)
from velvet_gate.models import Message

FORBIDDEN_TOKENS = ("vespera", "vess", "nocturne", "onlyfans", "goth")


class TestPersona(unittest.TestCase):
    def test_default_prompt_contains_zero_forbidden_literals(self):
        lowered = DEFAULT_SYSTEM_PROMPT.lower()
        for token in FORBIDDEN_TOKENS:
            self.assertNotIn(
                token, lowered, f"Forbidden token '{token}' found in default prompt"
            )

    def test_default_prompt_contains_required_safety_rails(self):
        lowered = DEFAULT_SYSTEM_PROMPT.lower()
        self.assertIn("never discuss explicit", lowered)
        self.assertIn("never quote", lowered)
        self.assertIn("never arrange in-person", lowered)
        self.assertIn("never claim to be human", lowered)

    def test_load_profile_missing_path_returns_none(self):
        self.assertIsNone(load_profile("/nonexistent/path/profile.json"))

    def test_load_profile_parses_json_string(self):
        prof = load_profile('{"name": "Nova", "texting_style": "direct"}')
        self.assertIsNotNone(prof)
        self.assertEqual(prof["name"], "Nova")

    def test_profile_override_alters_system_prompt(self):
        prompt = build_system_prompt({"name": "Aria", "texting_style": "Short & dry"})
        self.assertIn("Creator name: Aria", prompt)
        self.assertIn("Texting style: Short & dry", prompt)

    def test_build_messages_structure(self):
        history = [Message("user", "hi"), Message("assistant", "hello")]
        msgs = build_messages("SYS", history, "how are you?", window=8)
        self.assertEqual(msgs[0], {"role": "system", "content": "SYS"})
        self.assertEqual(msgs[-1], {"role": "user", "content": "how are you?"})
        self.assertEqual(len(msgs), 4)


if __name__ == "__main__":
    unittest.main()
