# Velvet Gate

**AI Concierge System for High-Class Escorts Transitioning to Online Content**

> “Only the money gets through.”

Velvet Gate is a private AI system that handles socials, Reddit, basic chatting, and content grunt work for busy high-class providers. It speaks in their voice, scores every lead by spend potential, and only alerts the creator when a high-value client appears so they can take over and close.

---

## Current Status (Nov 5, 2026)

| Area | Status |
|------|--------|
| Product brief & architecture | Complete |
| Hermes agent plan | Complete |
| **Phase 1 Step 1 — Foundation** | **Done** |
| **Phase 1 Step 2 — Scoring Hardening** | **Done** |
| Phase 1 Step 3 — Telegram Alert Path | **Next** |
| Creator questionnaire webapp | Ready to deploy |
| Core Python package (`velvet_gate/`) | In place |
| Tests (scoring, safety, persona, telegram, etc.) | Present |

**Next focus:** Phase 1 Step 3 — Telegram bot + high-score alerts + takeover link.

---

## Quick Links

- [Product Brief](docs/PRODUCT_BRIEF.md)
- [Technical Architecture](architecture/ARCHITECTURE.md)
- [Hermes Agent Plan](agents/HERMES_AGENT_PLAN.md)
- [Phase 1 Build Plan](phases/PHASE_1.md)
- [Operator Starter Guide](docs/OPERATOR_STARTER.md)
- [Creator Questionnaire](docs/CREATOR_QUESTIONNAIRE.md)
- [Text Message Templates](docs/TEXT_MESSAGE_TEMPLATES.md)
- [Creator Profile Webapp](webapp/) → deploy on Streamlit Community Cloud

---

## Repo Structure

```
velvet_gate/          # Core package (scoring, persona, safety, telegram, store, llm)
webapp/               # Creator questionnaire Streamlit app
docs/                 # Product, operator, and onboarding docs
agents/               # Hermes orchestration plan
architecture/         # Architecture + ADRs
phases/               # Phase 1 plan
tests/                # Unit tests
config/               # Example creator profile
```

---

## Creator Onboarding Flow

1. Deploy `webapp/app.py` on Streamlit Community Cloud (free)
2. Send the personal text template with the live link
3. Creator fills questionnaire + optional voice sample
4. Creator downloads files and uploads them back on the same page
5. Operator locks the persona profile into the system

---

## Base Assets Reused

- Vespera persona-agent (`bstrickland415/persona-agent`)
- Lead scoring patterns
- Persona lock approach
- Orb-style memory concepts

---

## License
Private. All rights reserved.
