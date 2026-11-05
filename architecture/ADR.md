# Velvet Gate — Architecture Decision Record (ADR)

**Status:** Accepted — Phase 1, Step 1 (Foundation)  
**Date:** 2026-11-05  
**Supersedes:** `ARCHITECTURE.md` (draft, non-normative for Step 1)  
**Base repo:** `persona-agent` (`app.py` 200 lines + `requirements.txt`: `streamlit`, `requests`; Groq `llama-3.1-8b-instant`, `temperature=0.92`, `max_tokens=240`, last-8 history window, rule-based scoring inline in `call_persona_llm`)

---

## 1. Purpose & Scope

Step 1 is **Foundation only**: fork `persona-agent` into `velvet-gate`, rename to Velvet Gate, extract a clean `velvet_gate/` package, and **prove scoring + memory still work** after the refactor. No new channel adapters, no dashboard rebuild, no LLM-judge scoring, no vector DB in Step 1 — those are later Phase 1 steps.

This ADR is normative for the Core Engineer implementing Step 1. Where it conflicts with `ARCHITECTURE.md`, this ADR wins.

---

## 2. Decisions

### ADR-001 — Package layout (monolith, one package)

```
velvet-gate/
├── velvet_gate/
│   ├── __init__.py          # __version__, public re-exports only
│   ├── config.py            # env/config loading, paths, knobs
│   ├── core.py              # Orchestrator: route one inbound message end-to-end
│   ├── scoring.py           # Lead scoring engine (pure, no I/O)
│   ├── safety.py            # Refusal patterns, audit log, kill switches, escalation
│   ├── persona.py           # Persona/profile loading + neutral default
│   ├── store.py             # Conversation short-term memory + regulars persistence
│   ├── telegram.py          # Telegram Bot API alert router (outbound only in Step 1)
│   ├── llm.py               # Groq chat client (extracted from call_persona_llm)
│   └── models.py            # Shared dataclasses / TypedDicts (ScoreResult, Message, …)
├── webapp/
│   └── app.py               # Streamlit UI — thin shell over velvet_gate.core (only file Streamlit runs)
├── config/
│   └── creator_profile.example.json   # schema example; real profile never committed
├── data/                    # runtime, gitignored: regulars.json, audit.jsonl
├── architecture/  docs/  phases/  agents/
└── requirements.txt
```

**Rationale:** Matches the modules named in the task (`core/scoring/safety/persona/telegram/store`) plus the two inevitable extractions (`llm`, `config`) that already exist inline in the base `app.py`. One package, no services, no async framework — Step 1 is a Streamlit monolith. Modules communicate only through `models.py` types and the interfaces in §4; no module imports Streamlit except `webapp/app.py`.

**Consequence:** `webapp/app.py` keeps the existing 3-page structure (Chat Test / Dashboard / Settings) in Step 1; it only changes to call `core.handle_message(...)` instead of its own `call_persona_llm`.

### ADR-002 — Default persona: neutral creator concierge (no Vespera literals)

The shipped default persona **must NOT contain** any of:

- Names/aliases: `Vespera`, `Vess`, `Nocturne`
- Forced sexual content or explicit/erotic role-play language
- Goth / OnlyFans-specific identity, aesthetic, or content references
- Any instruction to deceive, deny being an AI, or keep character at all costs

**Default persona (normative):** a neutral **creator concierge** that handles discovery and qualification only:
- Tone: warm, professional, concise; short messages.
- Job: greet, answer general questions about availability/content categories, qualify intent and budget seriousness, never quote or collect payment, never arrange logistics.
- Handoff: on a High score, reply with a holding/escalation line (creator will take over).

**Creator override:** at runtime, `persona.py` loads a **creator profile JSON** (see §4.4) from `config/creator_profile.json` (or `$VG_CREATOR_PROFILE` path, or a per-creator directory in later phases). A valid profile replaces the default system prompt entirely. **No creator-specific text is hardcoded in code, ever.**

**Rationale:** The base `SYSTEM_PROMPT` in `persona-agent/app.py` is precisely the Vespera persona above. Shipping it under Velvet Gate branding would violate the product/safety intent and make the product unsellable to non-goth, non-OnlyFans creators. Neutral-by-default + runtime override is the only safe generic starting point.

**Verification (Step 1 acceptance):** `rg -i "vespera|vess|nocturne|onlyfans|goth"` over `velvet_gate/` and `webapp/` returns **zero** hits in shipped code/prompts (docs/history exempt). A unit test asserts the default system prompt contains none of those tokens.

### ADR-003 — Scoring: deterministic Low / Medium / High (rule-based first)

Scoring is **pure and deterministic** in Step 1: `scoring.score_message(...)` takes message text + context and returns a `ScoreResult`. No LLM judge, no network, no randomness — same input always yields the same output, so it is unit-testable.

Tiers (normative thresholds, 0–100 scale):

| Tier | Score | System behaviour |
|------|-------|------------------|
| **Low** | 0–39 | AI handles; polite soft-close / fade if no intent |
| **Medium** | 40–69 | AI keeps warm, continues qualifying, flags conversation |
| **High** | 70–100 | Forced escalation: holding reply + Telegram alert + creator takeover required |

`ScoreResult` fields: `score: int`, `tier: Literal["low","medium","high"]`, `reason: str` (one-line human explanation), `signals: list[str]` (machine-readable tags, e.g. `"money_language"`, `"returning_user"`, `"low_intent"`), `action: str` (one of `soft_close` / `keep_warm` / `escalate`).

Signals (Step 1 set, in priority order):
1. **Money language** (`"how much"`, `"price"`, `"cost"`, `"rate"`, `"pay"`, `"subscription"`, `"custom"`, `"pack"`, `"unlock"`, `"buy"`, `"budget"` …) → strong positive.
2. **Low-intent language** (`"free"`, `"just looking"`, `"no money"`, `"broke"`, `"send nudes"`, `"send pics"` …) → strong negative (floor).
3. **Seriousness / consistency** — multi-turn engagement, specific (non-generic) questions, follow-up on previous answer → moderate positive.
4. **Returning-user bonus** — `store.is_regular(user_id)` is true → fixed bonus (default `+10`, capped so total ≤ 100).

Base score starts at 25 (preserves base-app behaviour). Thresholds 40 / 70 are constants in `config.py`, not magic numbers in `scoring.py`.

**Rationale:** Preserves the working base logic (base score 25, money→78/`whale`, 40–69 `mid`, else `time-waster`) while renaming tiers to the product vocabulary (Low/Medium/High) and making the computation inspectable. The `reason` + `signals` output is what the dashboard and Telegram alert display, so it must be generated at score time, not reconstructed later.

### ADR-004 — Safety: refusal-first, auditable, killable

Safety is a **gate, not a prompt suggestion**. Order of operations per inbound message:

1. `safety.check_kill_switches(...)` — global → per-channel → per-conversation. Any ON ⇒ refuse to call the LLM at all.
2. `safety.check_refusal_patterns(...)` on the inbound text — payment collection, in-person logistics/meeting arrangement, anything in the hard-refusal set ⇒ return a fixed safe reply, never call the LLM.
3. Score (ADR-003).
4. If High ⇒ `safety.escalation_reply(...)` is used as the LLM system suffix / forced reply and an alert is queued.
5. `safety.audit(...)` — **every** AI reply (including refusals and escalations) is appended to the audit log before it is returned.

Hard-refusal categories (Step 1, regex/keyword sets in `safety.py`, configurable via profile JSON in later phases):
- **Payment collection:** card details, payment links/handles, "send money", cash apps, crypto addresses, invoice requests.
- **In-person logistics:** meeting place/time, address, travel, "where are you", hotel, in-call arrangements.

Kill switches: three levels, all checked synchronously, all persisted in `store.py` so they survive restarts:
- `global` — one flag stops everything.
- `per-channel` — e.g. `telegram`, `reddit` (Step 1 only `telegram` + `chat_test` are real).
- `per-conversation` — by `conversation_id`.

Audit log: append-only JSONL (`data/audit.jsonl`), one line per AI message: `{ts, conversation_id, channel, user_id, tier, score, reply, signals[], refusal_triggered}`. Never log raw payment details beyond the trigger category.

### ADR-005 — Alert router: Telegram Bot API, outbound-only in Step 1

`telegram.py` is a **thin outbound client** over the Telegram Bot API (`POST https://api.telegram.org/bot<token>/sendMessage`). No inbound webhook/polling in Step 1 — takeover lives in the dashboard; the Telegram message carries a **takeover deep link** (`$VG_DASHBOARD_URL/conversation/<id>` or `?takeover=<id>`).

Alert payload (normative fields): `score`, `tier`, `summary` (1–2 lines, from `core`), `last_messages` (last 3, truncated), `takeover_link`, `reason`/`signals`.

Rules:
- Fire **only** on transition into High (not on every subsequent High message in the same conversation) — dedupe key `conversation_id + tier==high`, tracked in `store.py`.
- Missing `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` ⇒ alert is a logged no-op (`alert_status="skipped_no_credentials"`), never an exception that breaks chat.
- Failures (network/HTTP) are caught, logged, and returned as `alert_status="failed:<err>"`; chat flow continues.

### ADR-006 — Memory: in-memory short-term + JSON persistence for regulars

Two tiers, matching the base app:
- **Short-term:** last 8 messages per conversation (base behaviour), held in `store.ConversationStore` in memory; also mirrors the Streamlit session-state shape so `webapp/app.py` keeps working.
- **Long-term regulars:** `store.RegularsStore` — a JSON file (`data/regulars.json`, atomic write via temp-file + rename) keyed by `user_id` → `{first_seen, last_seen, message_count, max_score, tier, notes}`. Loaded at startup, saved on High score and on explicit `mark_regular(...)`.

No SQLite, no Qdrant, no embeddings in Step 1 (explicitly deferred — see §6).

### ADR-007 — LLM access: single Groq client, persona prompt assembled by `persona.py`

`llm.py` owns the HTTP call (Groq `llama-3.1-8b-instant`, `temperature=0.92`, `max_tokens=240`, 30s timeout — all from `config.py`). It receives a fully-assembled `messages` list and returns text; it knows nothing about personas or scoring. `persona.py` assembles the system prompt (default or creator profile) and `core.py` stitches `history + user message` in the base-app order.

---

## 3. Module responsibilities

| Module | Owns | Must NOT |
|--------|------|----------|
| `config.py` | Env vars, paths, thresholds, model/temperature, prompt-history window | Any business logic |
| `models.py` | Dataclasses/TypedDicts shared across modules | I/O, imports of other `velvet_gate` modules |
| `persona.py` | Default prompt, profile load/validate, prompt assembly | Scoring, safety, LLM calls |
| `scoring.py` | `score_message`, thresholds, signals | I/O, LLM, Streamlit |
| `safety.py` | Refusal patterns, escalation text, kill-switch checks, audit append | LLM calls, scoring math |
| `store.py` | Conversation buffers, regulars JSON, kill-switch persistence, alert dedupe | LLM, Telegram HTTP |
| `telegram.py` | Bot API send, payload formatting | Scoring, safety decisions |
| `llm.py` | Groq HTTP request/response | Prompt content, scoring |
| `core.py` | End-to-end orchestration in ADR-004 order | Rendering/UI |

---

## 4. Interface contracts (normative)

All functions are synchronous in Step 1. Types below are `models.py` definitions (Python 3.11, stdlib only).

### 4.1 Shared types (`models.py`)

```python
@dataclass
class Message:            # one chat turn
    role: str             # "user" | "assistant"
    content: str

@dataclass
class ScoreResult:
    score: int            # 0..100
    tier: Literal["low", "medium", "high"]
    reason: str           # one-line human explanation
    signals: list[str]    # e.g. ["money_language", "returning_user"]
    action: Literal["soft_close", "keep_warm", "escalate"]

@dataclass
class HandleResult:       # core.handle_message return value
    reply: str
    score: ScoreResult
    conversation_id: str
    alert_status: str     # "sent" | "skipped_not_high" | "skipped_no_credentials" | "failed:<err>"
    refused: bool
    escalated: bool
    audit_id: str
```

### 4.2 Config (`config.py`)

```python
def load_config() -> Config
# Config fields: groq_api_key, groq_model, temperature, max_tokens,
# history_window (=8), score_base (=25), medium_threshold (=40), high_threshold (=70),
# returning_user_bonus (=10), telegram_bot_token, telegram_chat_id,
# dashboard_url, creator_profile_path, data_dir, regulars_path, audit_path
```

### 4.3 Scoring (`scoring.py`) — pure, no I/O

```python
def score_message(text: str, *, is_returning_user: bool = False,
                  history: list[Message] | None = None) -> ScoreResult
def tier_for_score(score: int) -> Literal["low", "medium", "high"]
```

### 4.4 Persona (`persona.py`)

```python
DEFAULT_SYSTEM_PROMPT: str            # neutral concierge, ADR-002 — no Vespera literals

def load_profile(path: str | None = None) -> dict | None
    # Returns parsed creator profile dict, or None if absent/invalid (never raises).

def build_system_prompt(profile: dict | None = None) -> str
    # profile present  -> assemble from profile JSON fields
    #                  (name, voice/tone, boundaries, rate_language:null, soft_close, escalation)
    # profile absent   -> return DEFAULT_SYSTEM_PROMPT

def build_messages(system_prompt: str, history: list[Message],
                   user_text: str, *, window: int = 8) -> list[dict]
    # [{"role":"system",...}, ...last `window` history..., {"role":"user",...}]
```

Creator profile JSON schema (example in `config/creator_profile.example.json`):
`{ "creator_id": str, "display_name": str, "voice": str, "boundaries": [str],
   "soft_close": str, "escalation": str, "refusal_patterns_extra": [str] }`
`rate_language` is intentionally absent in Step 1 — payment talk is refused by safety (ADR-004).

### 4.5 Safety (`safety.py`)

```python
REFUSAL_CATEGORIES: dict[str, list[str]]  # {"payment_collection": [...], "in_person_logistics": [...]}

def check_kill_switches(store, *, channel: str, conversation_id: str) -> bool
    # True if ANY level (global / channel / conversation) is ON. Pure check, no side effects.

def check_refusal_patterns(text: str) -> str | None
    # Returns the matched category name, or None. Case-insensitive substring/regex.

def refusal_reply(category: str) -> str          # fixed safe reply, no LLM
def escalation_reply() -> str                     # fixed High-tier holding reply
def soft_close_reply() -> str                     # fixed Low-tier fade reply (optional LLM-free path)

def audit(store, *, conversation_id, channel, user_id, result: HandleResult,
          reply: str, refusal_category: str | None = None) -> str
    # Appends one JSONL line; returns the audit entry id (uuid4 hex).
```

### 4.6 Store (`store.py`)

```python
class ConversationStore:
    def get_history(self, conversation_id: str) -> list[Message]
    def append(self, conversation_id: str, message: Message) -> None
    def list_conversations(self) -> list[dict]  # {id, last_ts, preview, score, tier} for dashboard

class RegularsStore:
    def __init__(self, path: str)          # loads JSON on construction
    def is_regular(self, user_id: str) -> bool
    def record(self, user_id: str, *, score: int, tier: str) -> None   # upsert + atomic save
    def get(self, user_id: str) -> dict | None

class KillSwitchStore:                      # persisted inside regulars JSON file's sibling or same file
    def is_on(self, level: str, key: str = "") -> bool   # level in {"global","channel","conversation"}
    def set(self, level: str, key: str, on: bool) -> None

def already_alerted_high(store, conversation_id: str) -> bool
def mark_alerted_high(store, conversation_id: str) -> None
```

### 4.7 Telegram (`telegram.py`) — outbound only

```python
def send_high_alert(*, config, conversation_id: str, score: ScoreResult,
                    summary: str, last_messages: list[Message],
                    takeover_link: str) -> str
    # Returns alert_status string (see HandleResult). Never raises.

def format_alert_message(...) -> str      # score, tier, reason/signals, summary, last 3 msgs, link
def build_takeover_link(config, conversation_id: str) -> str
```

### 4.8 LLM (`llm.py`)

```python
def chat_completion(config, messages: list[dict]) -> str
    # Groq POST; returns assistant text. Raises LLMError on failure (core converts to safe reply).
class LLMError(Exception): ...
```

### 4.9 Core (`core.py`) — the orchestrator

```python
def handle_message(*, text: str, conversation_id: str, channel: str = "chat_test",
                   user_id: str = "anonymous", config=None, stores=None) -> HandleResult
```

Exact Step 1 flow (mirrors ADR-004):
1. Load/create stores + config (cached module-level if not injected).
2. `check_kill_switches(...)` → if ON: `reply = refusal_reply("kill_switch")`, `refused=True`, audit, return.
3. `check_refusal_patterns(text)` → if matched: fixed refusal reply, `refused=True`, audit, return. **No LLM call.**
4. `score_message(text, is_returning_user=regulars.is_regular(user_id), history=...)`.
5. Pick reply path: High → `escalation_reply()` (LLM-free holding line; LLM reply discarded/not called); Low/Medium → `llm.chat_completion(config, persona.build_messages(...))`. On `LLMError` or missing `GROQ_API_KEY`: return the base-app style error string as a normal reply with `score` preserved (never raise out of `handle_message`).
6. If High and not `already_alerted_high(...)`: `telegram.send_high_alert(...)`; `mark_alerted_high(...)`.
7. If High: `regulars.record(user_id, score, tier)`.
8. Append user + assistant turns to `ConversationStore`; `safety.audit(...)`; return `HandleResult`.

---

## 5. Step 1 acceptance criteria

1. `python -c "import velvet_gate.core"` succeeds; `webapp/app.py` runs under Streamlit and Chat Test works end-to-end.
2. Same Groq model/params/history window as base; scoring outputs match base behaviour on the base app's canonical phrases (`"how much"` → ~78/high-tier-equivalent, `"free"` → 12/low).
3. No Vespera literals in shipped code (ADR-002 grep test + prompt test pass).
4. Payment/logistics phrases produce a refusal reply with **zero** Groq calls (assert via mock).
5. High-tier message produces `alert_status` in `{sent, skipped_no_credentials, failed:*}` without raising when Telegram env vars are absent.
6. Regulars JSON round-trips: record → new process → `is_regular` still true.
7. Audit JSONL gains exactly one line per AI reply, including refusals.

---

## 6. Explicitly deferred (not Step 1)

Reddit/X/Instagram adapters; Telegram inbound polling/webhook; LLM-judge scoring; dashboard takeover/kill-switch UI (Phase 1 Step 4); content helper; multi-creator support; SQLite/Qdrant; auth; deployment. Profile-driven refusal-pattern extension and per-channel kill-switch UI are Phase 1 Steps 4–5.

---

## 7. Risks & mitigations

| Risk | Mitigation |
|------|-----------|
| Fork drift from base `persona-agent` | Keep `webapp/app.py` behaviour identical in Step 1; only the call site changes |
| Persona rewrite breaks chat quality | Default prompt stays short/instructive; creator profile override is the real tuning path |
| JSON file corruption on crash | Atomic writes (temp + `os.replace`); tolerant load (corrupt file → empty store + warning log) |
| Alert spam on repeated High messages | `already_alerted_high` dedupe per conversation (ADR-005) |
