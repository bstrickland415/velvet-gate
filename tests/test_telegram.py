"""Unit tests for velvet_gate.telegram"""

from __future__ import annotations

import unittest
from unittest.mock import patch, MagicMock

from velvet_gate.config import Config
from velvet_gate.models import Message, ScoreResult
from velvet_gate.telegram import (
    build_takeover_link,
    format_alert_message,
    send_high_alert,
    build_alert_text,
)


class TestTelegram(unittest.TestCase):

    def test_build_takeover_link(self):
        config = Config(dashboard_url="https://example.com/dash")
        link = build_takeover_link(config, "chat-123")
        self.assertEqual(link, "https://example.com/dash/conversation/chat-123")

        config_no_url = Config(dashboard_url="")
        self.assertEqual(build_takeover_link(config_no_url, "chat-123"), "")

    def test_format_alert_message(self):
        score = ScoreResult(
            score=85,
            tier="high",
            reason="High budget intent",
            signals=["money_language"],
            action="escalate",
        )
        messages = [
            Message("user", "Hello"),
            Message("assistant", "Hi there"),
            Message("user", "What is your rate for custom content?"),
        ]
        text = format_alert_message(
            conversation_id="chat-123",
            score=score,
            summary="What is your rate for custom content?",
            last_messages=messages,
            takeover_link="https://example.com/dash/conversation/chat-123",
        )
        self.assertIn("HIGH", text)
        self.assertIn("Score: 85", text)
        self.assertIn("High budget intent", text)
        self.assertIn("What is your rate for custom content?", text)
        self.assertIn("https://example.com/dash/conversation/chat-123", text)

    @patch("velvet_gate.telegram.requests.post")
    def test_send_high_alert_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_post.return_value = mock_resp

        config = Config(
            telegram_bot_token="test_token",
            telegram_chat_id="123456",
            dashboard_url="https://example.com",
        )
        score = ScoreResult(score=90, tier="high", reason="Whale", action="escalate")
        status = send_high_alert(
            config=config,
            conversation_id="chat-abc",
            score=score,
            summary="I want custom work",
        )
        self.assertEqual(status, "sent")
        mock_post.assert_called_once()

    def test_send_high_alert_no_credentials(self):
        config = Config(telegram_bot_token="", telegram_chat_id="")
        score = ScoreResult(score=90, tier="high", reason="Whale", action="escalate")
        status = send_high_alert(
            config=config,
            conversation_id="chat-abc",
            score=score,
        )
        self.assertEqual(status, "skipped_no_credentials")

    @patch("velvet_gate.telegram.requests.post")
    def test_send_high_alert_failure(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.ok = False
        mock_resp.status_code = 400
        mock_resp.json.return_value = {"description": "Bad Request"}
        mock_post.return_value = mock_resp

        config = Config(
            telegram_bot_token="test_token",
            telegram_chat_id="123456",
        )
        score = ScoreResult(score=90, tier="high", reason="Whale", action="escalate")
        status = send_high_alert(
            config=config,
            conversation_id="chat-abc",
            score=score,
        )
        self.assertTrue(status.startswith("failed:400"))

    def test_build_alert_text_compat(self):
        lead = {
            "score": 80,
            "reason": "Test reason",
            "preview": "Test preview",
        }
        text = build_alert_text(lead, takeover_url="https://example.com")
        self.assertIn("Score: 80", text)
        self.assertIn("Test reason", text)
        self.assertIn("https://example.com", text)


if __name__ == "__main__":
    unittest.main()
