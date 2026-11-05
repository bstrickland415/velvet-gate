# Phase 1 — Core Build Plan

**Goal:** Working single-creator system with Telegram alerts + takeover + basic dashboard.

**Estimated effort:** 2–3 weeks of focused work

---

## Phase 1 Deliverables

1. Forked and renamed Vespera agent → Velvet Gate core
2. Hardened lead scoring (Low / Medium / High)
3. Telegram bot for alerts + one-click takeover
4. Basic creator dashboard (lead list + takeover + kill switch)
5. Single persona support with locked voice
6. Safety rails enforced
7. Working end-to-end flow: message → score → alert → takeover

---

## Task Breakdown

### 1. Repo & Foundation
- [ ] Fork `bstrickland415/persona-agent` into `velvet-gate`
- [ ] Rename core modules and clean branding
- [ ] Set up basic config for multi-persona later

### 2. Scoring Engine
- [ ] Formalize scoring rules into clear tiers
- [ ] Add returning-user bonus
- [ ] Expose score + reason in every conversation

### 3. Telegram Integration
- [ ] Create Telegram bot
- [ ] Alert format (score, summary, last messages, takeover button)
- [ ] Takeover webhook / deep link that opens the conversation in the dashboard

### 4. Dashboard
- [ ] Live ranked lead list
- [ ] One-click Take Over action
- [ ] Kill switch per conversation / channel
- [ ] Simple conversation view

### 5. Persona + Safety
- [ ] Load locked persona profile
- [ ] Enforce hard refusal patterns
- [ ] Soft-close language for low scores
- [ ] Escalation language for high scores

### 6. End-to-End Test
- [ ] Simulate low / medium / high leads
- [ ] Confirm alerts fire correctly
- [ ] Confirm takeover works
- [ ] Confirm AI never crosses safety lines

---

## Definition of Done (Phase 1)
A creator can:
- Point a Telegram bot at the system
- Have the AI handle and score conversations
- Receive an alert when a high-value lead appears
- Take over with one click
- Pause the system instantly if needed
