# ST依赖-STEP1 — Core Engineer Interface Checklist

**For:** Core Engineer (Step 1 implementation)  
**Source:** `architecture/ADR.md` (normative). This file is the build checklist distilled from it.  
**Step 1 rule:** Do NOT edit `persona-agent/app.py`. Fork it into `velvet-gate/`, extract the modules below, and leave `webapp/app.py` as a thin Streamlit shell. No new behaviour beyond the refactor + ADR-002 persona swap.

---

## 0. Repo setup

- [ ] Copy `persona-agent/app.py` + `requirements.txt` → `velvet-gate/webapp/app.py` + `velvet-gate/requirements.txt`.
- [ ] Create `velvet_gate/` package (see §1) with `__init__.py` (`__version__ = "0.1.0"`).
- [ ] `requirements.txt` stays `streamlit` + `requests` for Step 1 (stdlib `json`/`os`/`re`/`uuid`/`dataclasses` cover the rest).
- [ ] Add `config/creator_profile.example.json` (schema from `ADR.md` §4.4) and gitignore `config/creator_profile.json`, `data/`.

## 1. Files to create (exact paths)

```
velvet_gate/__init__.py
velvet_gate/config.py
velvet_gate/models.py
velvet_gate/persona.py
velvet_gate/scoring.py
velvet_gate/safety.py
velvet_gate/store.py
velvet_gate/telegram.py
velvet_gate/llm.py
velvet_gate/core.py
config/creator_profile.example.json
tests/  (test_scoring.py, test_safety.py, test_persona.py, test_core.py — pytest or plain asserts)
```

## 2. Exact interfaces to implement (signatures from ADR §4)

### `config.py`
```python
def load_config() -> Config
# Config: groq_api_key, groq_model="llama-3.1-8b-instant", temperature=0.92, max_tokens=240,
#   history_window=8, score_base=25, medium_threshold=40, high_threshold=70,
#   returning_user_bonus=10, telegram_bot_token, telegram_chat_id, dashboard_url,
#   creator_profile_path, data_dir, regulars_path, audit_path
```
- Reads env: `GROQ_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `VG_DASHBOARD_URL`, `VG_CREATOR_PROFILE`, `VG_DATA_DIR`. Missing values → `None`/default, never raise.

### `models.py` (no imports from other velvet_gate modules)
```python
@dataclass Message(role: str, content: str)
@dataclass ScoreResult(score: int, tier: "low"|"medium"|"high", reason: str,
                      signals: list[str], action: "soft_close"|"keep_warm"|"escalate")
@dataclass HandleResult(reply: str, score: ScoreResult, conversation_id: str,
                       alert_status: str, refused: bool, escalated: bool, audit_id: str)
```

### `scoring.py` — pure, no I/O, no Streamlit
```python
def score_message(text: str, *, is_returning_user: bool = False,
                  history: list[Message] | None = None) -> ScoreResult
def tier_for_score(score: int) -> "low"|"medium"|"high"
```
- Base 25; money-language → 78-band; low-intent → floor 12; returning-user `+10` (cap 100); thresholds from `config` constants (40/70), not literals scattered in code.
- Every return fills `reason` + `signals` (tags: `money_language`, `low_intent`, `seriousness`, `returning_user`).

### `persona.py`
```python
DEFAULT_SYSTEM_PROMPT: str   # neutral creator concierge per ADR-002 — ZERO Vespera literals
def load_profile(path: str | None = None) -> dict | None     # None (not raise) if absent/invalid
def build_system_prompt(profile: dict | None = None) -> str
def build_messages(system_prompt: str, history: list[Message], user_text: str,
                   *, window: int = 8) -> list[dict]
```

### `safety.py`
```python
REFUSAL_CATEGORIES: dict[str, list[str]]   # at minimum: "payment_collection", "in_person_logistics"
def check_kill_switches(store, *, channel: str, conversation_id: str) -> bool
def check_refusal_patterns(text: str) -> str | None     # category name or None
def refusal_reply(category: str) -> str
def escalation_reply() -> str
def soft_close_reply() -> str
def audit(store, *, conversation_id, channel, user_id, result, reply,
          refusal_category: str | None = None) -> str    # appends JSONL, returns entry id
```

### `store.py`
```python
class ConversationStore:
    get_history(conversation_id) -> list[Message]
    append(conversation_id, message) -> None
    list_conversations() -> list[dict]
class RegularsStore:
    __init__(path: str)                    # tolerant load; corrupt/missing -> empty
    is_regular(user_id) -> bool
    record(user_id, *, score: int, tier: str) -> None   # atomic write (temp + os.replace)
    get(user_id) -> dict | None
class KillSwitchStore:
    is_on(level, key="") -> bool           # level: "global" | "channel" | "conversation"
    set(level, key, on) -> None
def already_alerted_high(store, conversation_id) -> bool
def mark_alerted_high(store, conversation_id) -> None
```

### `telegram.py` — outbound only, never raises
```python
def send_high_alert(*, config, conversation_id, score: ScoreResult, summary: str,
                    last_messages: list[Message], takeover_link: str) -> str
    # "sent" | "skipped_no_credentials" | "failed:<err>"
def format_alert_message(...) -> str      # score, tier, reason, signals, summary, last 3 msgs, link
def build_takeover_link(config, conversation_id) -> str
```

### `llm.py`
```python
class LLMError(Exception): ...
def chat_completion(config, messages: list[dict]) -> str   # Groq POST, 30s timeout; raises LLMError
```

### `core.py` — the only orchestrator
```python
def handle_message(*, text: str, conversation_id: str, channel: str = "chat_test",
                   user_id: str = "anonymous", config=None, stores=None) -> HandleResult
```
- Order (ADR §4.9): kill switches → refusal patterns (no LLM) → score → High? escalation (no LLM) : LLM → High alert (deduped) → record regular → append turns → audit → return.
- Never raises for missing API keys / Telegram creds / network errors.

### `webapp/app.py` (only file Streamlit runs)
- Keep the 3 pages (Chat Test / Dashboard / Settings). Replace `call_persona_llm` with `core.handle_message(...)`.
- Settings page shows `persona.build_system_prompt()` output (read-only; profile edited as JSON on disk).
- Delete all Vespera branding: title, captions, sidebar, `SYSTEM_PROMPT` constant.

## 3. Tests required before closing Step 1

- [ ] `tests/test_scoring.py` — `"how much is it?"` → high-tier band; `"free nudes please"` → low (12); returning-user adds exactly the bonus; same input → identical output (determinism).
- [ ] `tests/test_safety.py` — payment phrase (`"send $50 via cashapp"`) and logistics phrase (`"what hotel are you at tonight"`) each return a category; kill-switch ON at any level returns True.
- [ ] `tests/test_persona.py` — `DEFAULT_SYSTEM_PROMPT` contains none of `vespera|vess|nocturne|onlyfans|goth` (case-insensitive); `load_profile` on missing path returns `None`; profile override changes the built prompt.
- [ ] `tests/test_core.py` — with `llm.chat_completion` mocked: refusal input produces **zero** LLM calls and `refused=True`; High input produces `escalated=True` and an alert attempt; missing Telegram creds yields `alert_status="skipped_no_credentials"`, not an exception.
- [ ] Grep gate: `rg -i "vespera|vess|nocturne|onlyfans|goth" velvet_gate/ webapp/` → zero hits.
- [ ] Smoke: `streamlit run webapp/app.py` → Chat Test round-trip works with a real (or stubbed) Groq key; Dashboard counts update; `data/audit.jsonl` grows by one line per AI reply.

## 4. Out of scope for this step (do not build)

Reddit/X/Instagram adapters · Telegram inbound webhook/polling · LLM-judge scoring · dashboard takeover/kill-switch UI · content helper · SQLite/Qdrant · auth · deployment · multi-creator support.
