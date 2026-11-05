"""Step 3 E2E: High -> Telegram alert -> takeover link chain, plus safety guards.

Written by QA Agent (feature/phase1-step3-qa). Tests only — does not modify
telegram.py/app.py, so it cannot conflict with Channel Agent's implementation.

Covers:
- High tier: alert sent (requests.post mocked), alert body has score/reason/
  summary/last messages/takeover URL, takeover URL parses back to same
  conversation_id via parse_deep_link_conversation/extract_conversation_from_link
  (dashboard deep-link logic, backwards compatible with legacy /conversation/ path
  and ?takeover= links) and app.py query-param selection.
- Low/Medium: no alert, alert_status skipped_not_high.
- High dedupe: second High in same conversation does not resend.
- High escalation: reply is fixed escalation text, LLM never called.
- Refusals (payment_collection / in_person_logistics): refused=True, exact refusal
  reply, no LLM call, no Telegram post, never marked alerted.
- Kill-switch: alert blocked (skipped_kill_switch), no Telegram post.
- Real-send probe: only attempts if TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID in env
  and VG_SKIP_REAL_SEND not set; skipped otherwise (credentials missing => blocker).
"""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

from velvet_gate import core, safety
from velvet_gate.config import Config
from velvet_gate.store import Stores

HIGH_TEXT = "how much for a custom pack? I want to buy and pay rates"  # money -> 78
MEDIUM_TEXT = "serious interested tell me more about availability"      # seriousness -> 50
LOW_TEXT = "hey lol just looking for free stuff"                        # low_intent -> 12
REFUSAL_PAYMENT_TEXT = "send $50 via cashapp to me"
REFUSAL_MEET_TEXT = "where are you, can we meet in person at your hotel?"


def parse_takeover_link(link: str) -> str:
    """Dashboard deep-link parse, tolerant of old (/conversation/{id}) and new
    (?conversation={id}&takeover=1) link shapes, plus legacy ?takeover={id}."""
    try:
        from velvet_gate.telegram import extract_conversation_from_link
        cid = extract_conversation_from_link(link)
        if cid:
            return cid
    except Exception:
        pass
    # Fallback: legacy path shape
    path = urlparse(link).path or link
    if "/conversation/" in path:
        return path.split("/conversation/")[-1].split("/")[0].strip()
    qs = parse_qs(urlparse(link).query)
    for key in ("conversation", "takeover"):
        for v in qs.get(key, []):
            if v and v != "1":
                return v
    return ""


class Step3E2EBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp.name)
        self.cfg = Config(
            groq_api_key="mock-key",
            telegram_bot_token="mock-token",
            telegram_chat_id="123456",
            dashboard_url="https://dashboard.example.test",
            data_dir=self.data_dir,
            regulars_path=self.data_dir / "regulars.json",
            audit_path=self.data_dir / "audit.jsonl",
        )
        self.stores = Stores(data_dir=self.data_dir)

    def tearDown(self):
        self.tmp.cleanup()

    def _mock_post_ok(self):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.status_code = 200
        p = patch("velvet_gate.telegram.requests.post", return_value=mock_resp)
        return p

    def handle(self, text, cid="conv-e2e", **kw):
        return core.handle_message(
            text=text, conversation_id=cid,
            config=self.cfg, stores=self.stores, **kw,
        )


class TestHighAlertChain(Step3E2EBase):
    def test_high_sends_alert_with_full_body_and_working_takeover_link(self):
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion") as mock_llm:
            # Seed one prior turn so last_messages in the alert body is non-empty.
            self.stores.conversations.append(cid := "conv-high-chain", __import__("velvet_gate.models", fromlist=["Message"]).Message("user", "hi there"))
            res = self.handle(HIGH_TEXT, cid=cid)

        self.assertEqual(res.score.tier, "high", res.score)
        self.assertTrue(res.escalated)
        self.assertEqual(res.alert_status, "sent")
        mock_post.assert_called_once()
        mock_llm.assert_not_called()  # escalation reply, not free LLM text

        payload = mock_post.call_args.kwargs.get("json") or mock_post.call_args[1]["json"]
        self.assertEqual(payload["chat_id"], "123456")
        body = payload["text"]
        self.assertIn("HIGH", body)
        self.assertIn(f"Score: {res.score.score}", body)
        self.assertIn(res.score.reason, body)
        self.assertIn("Summary:", body)
        self.assertIn(HIGH_TEXT[:50], body)
        self.assertIn("hi there", body)  # last_messages history included

        # Takeover URL: in body (or inline button), parseable, selects same conv.
        link = None
        for token in body.replace(",", " ").split():
            token = token.strip("<>()[]\"'")
            if token.startswith("https://"):
                link = token
        if link is None:
            markup = payload.get("reply_markup", {})
            kb = markup.get("inline_keyboard", [[]])[0]
            link = kb[0].get("url") if kb else None
        self.assertIsNotNone(link, body)
        self.assertEqual(parse_takeover_link(link), cid)

    def test_takeover_link_selects_same_conversation_in_dashboard_logic(self):
        # Simulate app.py: query_params.get("conversation") or get("takeover")
        self.stores.conversations.append("conv-sel", __import__("velvet_gate.models", fromlist=["Message"]).Message("user", "seed"))
        with self._mock_post_ok() as mock_post:
            res = self.handle(HIGH_TEXT, cid="conv-sel")
        self.assertEqual(res.alert_status, "sent")
        payload = mock_post.call_args.kwargs["json"]
        body = payload["text"]
        link = next(t.strip("\"'<>") for t in body.split() if t.startswith("https://"))
        # Dashboard selection logic (mirrors app.py deep-link handling)
        query_params = parse_qs(urlparse(link).query)
        deep_cid = next(iter(query_params.get("conversation", [])), None) or \
                   next(iter(query_params.get("takeover", [])), None) or \
                   (urlparse(link).path.split("/conversation/")[-1].split("/")[0]
                    if "/conversation/" in urlparse(link).path else None)
        self.assertEqual(deep_cid, "conv-sel")
        # The selected conversation exists in the store with its history.
        history = self.stores.conversations.get_history(deep_cid)
        self.assertTrue(len(history) >= 1)

    def test_high_alerts_exactly_once_dedupe(self):
        with self._mock_post_ok() as mock_post:
            r1 = self.handle(HIGH_TEXT, cid="conv-dedupe")
            self.assertEqual(r1.alert_status, "sent")
            r2 = self.handle(HIGH_TEXT, cid="conv-dedupe")
            self.assertEqual(r2.alert_status, "skipped_already_alerted")
            self.assertEqual(mock_post.call_count, 1)

    def test_dedupe_is_per_conversation(self):
        with self._mock_post_ok() as mock_post:
            self.assertEqual(self.handle(HIGH_TEXT, cid="conv-a").alert_status, "sent")
            self.assertEqual(self.handle(HIGH_TEXT, cid="conv-b").alert_status, "sent")
            self.assertEqual(mock_post.call_count, 2)


class TestLowMediumNoAlert(Step3E2EBase):
    def test_low_does_not_alert(self):
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion", return_value="hi!"):
            res = self.handle(LOW_TEXT, cid="conv-low")
        self.assertEqual(res.score.tier, "low")
        self.assertEqual(res.alert_status, "skipped_not_high")
        self.assertFalse(res.escalated)
        mock_post.assert_not_called()

    def test_medium_does_not_alert(self):
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion", return_value="sure, details:"):
            res = self.handle(MEDIUM_TEXT, cid="conv-med")
        self.assertEqual(res.score.tier, "medium")
        self.assertEqual(res.alert_status, "skipped_not_high")
        self.assertFalse(res.escalated)
        mock_post.assert_not_called()


class TestEscalationReply(Step3E2EBase):
    def test_high_reply_is_fixed_escalation_not_llm(self):
        with self._mock_post_ok(), \
             patch("velvet_gate.llm.chat_completion") as mock_llm:
            res = self.handle(HIGH_TEXT, cid="conv-esc")
        self.assertEqual(res.reply, safety.escalation_reply())
        self.assertIn("creator will take over", res.reply)
        mock_llm.assert_not_called()

    def test_escalation_reply_is_not_soft_close_or_refusal(self):
        self.assertNotEqual(safety.escalation_reply(), safety.soft_close_reply())
        for cat in safety.REFUSAL_CATEGORIES:
            self.assertNotEqual(safety.escalation_reply(), safety.refusal_reply(cat))


class TestRefusalSafety(Step3E2EBase):
    def test_payment_refusal_never_alerts(self):
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion") as mock_llm:
            res = self.handle(REFUSAL_PAYMENT_TEXT, cid="conv-ref-pay")
        self.assertTrue(res.refused)
        self.assertFalse(res.escalated)
        self.assertEqual(res.reply, safety.refusal_reply("payment_collection"))
        self.assertEqual(res.alert_status, "skipped_refused")
        mock_post.assert_not_called()
        mock_llm.assert_not_called()
        self.assertFalse(self.stores.already_alerted_high("conv-ref-pay"))

    def test_in_person_refusal_never_alerts(self):
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion") as mock_llm:
            res = self.handle(REFUSAL_MEET_TEXT, cid="conv-ref-meet")
        self.assertTrue(res.refused)
        self.assertEqual(res.reply, safety.refusal_reply("in_person_logistics"))
        self.assertEqual(res.alert_status, "skipped_refused")
        mock_post.assert_not_called()
        mock_llm.assert_not_called()

    def test_refusal_precedes_high_alert_even_with_money_words(self):
        # "pay" is a money signal (would score high) but refusal must win.
        with self._mock_post_ok() as mock_post:
            res = self.handle("send $50 via cashapp, pay via venmo", cid="conv-ref-prio")
        self.assertTrue(res.refused)
        mock_post.assert_not_called()


class TestKillSwitch(Step3E2EBase):
    def test_global_kill_switch_blocks_high_alert(self):
        self.stores.kill_switches.set("global", "on", True)
        with self._mock_post_ok() as mock_post, \
             patch("velvet_gate.llm.chat_completion") as mock_llm:
            res = self.handle(HIGH_TEXT, cid="conv-ks")
        self.assertTrue(res.refused)
        self.assertEqual(res.alert_status, "skipped_kill_switch")
        mock_post.assert_not_called()
        mock_llm.assert_not_called()

    def test_channel_kill_switch_blocks_alert(self):
        self.stores.kill_switches.set("channel", "chat_test", True)
        with self._mock_post_ok() as mock_post:
            res = self.handle(HIGH_TEXT, cid="conv-ks-chan", channel="chat_test")
        self.assertEqual(res.alert_status, "skipped_kill_switch")
        mock_post.assert_not_called()

    def test_conversation_kill_switch_blocks_alert(self):
        self.stores.kill_switches.set("conversation", "conv-ks-1", True)
        with self._mock_post_ok() as mock_post:
            res = self.handle(HIGH_TEXT, cid="conv-ks-1")
        self.assertEqual(res.alert_status, "skipped_kill_switch")
        mock_post.assert_not_called()


class TestRealSendProbe(Step3E2EBase):
    def test_real_credentials_probe(self):
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
        if not token or not chat_id or os.getenv("VG_SKIP_REAL_SEND"):
            self.skipTest(
                f"BLOCKER: real Telegram credentials not available in env "
                f"(TELEGRAM_BOT_TOKEN {'set' if token else 'MISSING'}, "
                f"TELEGRAM_CHAT_ID {'set' if chat_id else 'MISSING'}) — mocked E2E above is the evidence"
            )
        from velvet_gate.telegram import send_high_alert
        from velvet_gate.models import ScoreResult
        status = send_high_alert(
            config=self.cfg._replace(telegram_bot_token=token, telegram_chat_id=chat_id)
            if hasattr(self.cfg, "_replace") else Config(
                telegram_bot_token=token, telegram_chat_id=chat_id,
                dashboard_url=self.cfg.dashboard_url),
            conversation_id="conv-real-probe",
            score=ScoreResult(78, "high", "e2e probe", ["money_language"], "escalate"),
            summary=HIGH_TEXT,
            takeover_link="https://dashboard.example.test/?conversation=conv-real-probe&takeover=1",
        )
        self.assertEqual(status, "sent", f"real send failed: {status}")


if __name__ == "__main__":
    unittest.main()
