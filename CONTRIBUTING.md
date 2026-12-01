# Contributing to Velvet Gate

Thanks for looking at this. It's still pre-alpha and moving fast. The goal is to get Phase 1 solid enough that real creators can start using it.

## How to help

1. Look at the open issues labeled `help wanted` or `good first issue`
2. Comment on an issue if you want to take it
3. Fork → branch → PR

Small, focused PRs are better than big ones right now.

## Setup

```bash
git clone https://github.com/bstrickland415/velvet-gate.git
cd velvet-gate
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Useful starting points:
- `phases/PHASE_1.md` — current priorities
- `docs/PRODUCT_BRIEF.md` — what this is trying to become
- `architecture/ARCHITECTURE.md`
- `tests/` — existing test patterns

## Style notes

- Keep it simple. Prefer clear code over clever code.
- Match the existing structure when you can.
- If you touch scoring or safety paths, add or update tests.
- Don't commit API keys or real creator data.

## Communication

- Open an issue for bigger ideas or questions
- Tag me (`@bstrickland415`) if something is blocked
- I'm checking this regularly and will review PRs quickly

Appreciate any help that moves this closer to shipping.
