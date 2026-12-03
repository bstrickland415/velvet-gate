# Velvet Gate

**AI concierge for high-ticket creators.**  
It handles the noisy inbound, speaks in the creator’s actual voice, scores every lead, and only surfaces the ones worth closing.

> “Only the money gets through.”

**Status:** Working demo + solid foundation. Looking for serious contributors to help finish the production path.

---

## Live Demo

→ [Chat + Scoring + Dashboard](https://share.streamlit.io) *(replace with your real Streamlit URL)*  
→ [Creator Onboarding Form](https://share.streamlit.io) *(replace with your real URL)*

Try the two one-click buttons in the Chat page:
- **Simulate High Lead** — serious buyer energy
- **Simulate Freebie Bum** — classic time-waster

Then go to the Dashboard and hit **Take Over** on a high lead.

---

## What it already does

- Speaks *as* the creator (not a generic assistant)
- Scores every inbound message for spender potential
- Natural handoff language when a lead is ready
- One-click takeover + kill switches
- Creator profile system (voice, boundaries, rate style, red flags)
- Working Streamlit demo with dark professional UI
- Telegram alert plumbing (needs live credentials)

---

## What’s needed next (high leverage)

These are the pieces that turn this from a strong demo into something real operators will pay for:

| Priority | Item | Skills that help |
|----------|------|------------------|
| 1 | Live Telegram bot + end-to-end alert → takeover test | Python, Telegram Bot API |
| 2 | Deploy creator onboarding form + real profile ingestion | Streamlit / simple backend |
| 3 | Harden scoring with conversation-level signals | Python, light ML or rules engineering |
| 4 | Multi-creator support (tenant isolation) | Backend architecture |
| 5 | Simple billing / operator dashboard for multiple creators | Full-stack |

---

## Extras that would make this exceptional

If the right person shows up with the right skills, these are high-upside additions:

- Voice sample → style transfer / better persona lock
- Automatic conversation summarization for the operator
- Slack / Discord alert channels in addition to Telegram
- Lightweight CRM view (regulars, spend history, notes)
- Rate-card + availability calendar the AI can reference without inventing logistics
- Simple analytics (conversion rate from chat → takeover → close)

---

## Why this matters

High-ticket creators (escorts, premium companions, elite content creators) are drowning in low-quality inbound. Most existing tools are either too generic or too salesy. Velvet Gate is built to sound like *them*, protect their time, and only escalate real money.

The foundation is already more complete than most “AI side projects.” What’s missing is production hardening and a couple of focused contributors who want to ship something that actually gets used.

---

## Quick start for contributors

```bash
git clone https://github.com/bstrickland415/velvet-gate.git
cd velvet-gate
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Key files:
- `velvet_gate/persona.py` — how the creator voice is built
- `velvet_gate/scoring.py` — lead scoring logic
- `velvet_gate/core.py` — message orchestration
- `app.py` — full demo UI
- `config/creator_profile.json` — active persona
- `phases/PHASE_1.md` — original build plan

---

## Philosophy

- Speak as the creator, not about the creator
- Never collect payment or arrange real logistics in chat
- Always stay fluid and human — never go silent
- Only escalate real intent

---

## License

All rights reserved while in pre-alpha.  
Contributor PRs are welcome. Serious contributors will be credited and can discuss longer-term involvement.

---

Built by [@bstrickland415](https://github.com/bstrickland415).  
Open an issue or PR if you want to help turn this into something real.
