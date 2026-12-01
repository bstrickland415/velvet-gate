# Velvet Gate

AI concierge for high-class creators moving into online content.

It handles the noisy stuff — socials, Reddit, basic chat — speaks in the creator’s voice, scores every lead, and only pings the human when someone actually looks worth talking to.

> “Only the money gets through.”

**Status: Pre-alpha.** Phase 1 foundation and scoring are in. Looking for people who want to help finish the remaining pieces so this can ship.

---

## What’s built

- Core package (`velvet_gate/`) — scoring, persona, safety, Telegram, storage, LLM glue
- Creator questionnaire webapp (Streamlit)
- Tests for the important paths
- Architecture and phase docs

## What’s next (help wanted)

These are the highest-leverage things left:

1. **Telegram alert path** — high-score leads fire a message with a clean takeover link
2. **Live credentials + real creator onboarding** — get the first real profiles running
3. **Hardening & edge cases** around scoring and safety
4. **Dashboard / takeover flow** polish

If any of that sounds interesting, open an issue or just start a PR. I’m moving fast and will review quickly.

---

## Quick start for contributors

```bash
git clone https://github.com/bstrickland415/velvet-gate.git
cd velvet-gate
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Look at:
- `phases/PHASE_1.md` — current build plan
- `docs/PRODUCT_BRIEF.md` — what this is trying to be
- `architecture/ARCHITECTURE.md` — how the pieces fit
- `tests/` — existing coverage

---

## Repo layout

```
velvet_gate/     # core package
webapp/          # creator questionnaire (Streamlit)
docs/            # product + operator docs
agents/          # Hermes plan
architecture/    # architecture notes
phases/          # phase plans
tests/           # unit tests
config/          # example creator profile
```

---

## License

Currently private / all rights reserved while it’s in pre-alpha.  
If we open it further later, that will be decided then.

---

Built by [@bstrickland415](https://github.com/bstrickland415).  
DM or open an issue if you want to jump in.
