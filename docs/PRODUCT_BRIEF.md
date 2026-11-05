# Velvet Gate — Product Brief

**Version:** 0.1  
**Date:** November 5, 2026  
**Status:** Ready for build

---

## 1. One-Sentence Pitch
An AI that talks, posts, and filters for high-class escorts so they only have to show up when the money is real.

---

## 2. Core Problem
High-earning escorts who want to move into online content are time-poor. They cannot live in DMs, Reddit, or socials. They need a system that:

- Sounds exactly like them
- Qualifies spend potential in real time
- Alerts them only when a high-value lead appears
- Handles the rest of the grunt work (posting, basic replies, content suggestions)

---

## 3. Solution Overview
Velvet Gate is a multi-channel AI concierge that:

1. Maintains a locked persona per creator
2. Handles incoming conversations across Reddit, Telegram, and selected socials
3. Scores every lead live
4. Auto-responds in the creator’s voice for low/medium leads
5. Instantly alerts the creator when a high-value lead appears
6. Gives the creator one-click takeover so they can close

The creator’s only ongoing jobs are:
- Keeping content updated
- Occasionally training / correcting the AI
- Taking over the high-value conversations

---

## 4. Core Features (MVP)

### A. Persona Engine
- Locked voice profile per creator (texting style, soft-close language, boundaries, rate language)
- Training interface: paste past chats or mark good/bad AI replies
- Hard safety rails the AI never crosses

### B. Multi-Channel Inbox
Priority for v1:
1. Reddit (DMs + monitored posts)
2. Telegram
3. One additional social DM channel

### C. Lead Scoring + Alert System
Live scoring based on:
- Explicit money signals
- Seriousness of language
- Consistency
- Returning-user history

Tiers:
- **Low** → AI handles or soft-closes
- **Medium** → AI keeps warm + flags
- **High** → Instant alert + one-click Take Over

### D. Auto-Responder
Handles the first several messages in the creator’s exact voice, then escalates when score is high.

### E. Creator Dashboard
- Ranked live lead list
- One-click takeover
- Content library + upload
- Simple “Train the AI” panel
- Basic stats (conversations handled, alerts, conversion, time saved)

### F. Content Helper
- Caption suggestions
- Simple scheduling
- Content bank low warning

---

## 5. Extra Turnkey Features
- Regulars memory
- Rate card + availability calendar the AI can reference
- Suggested voice note / video replies for when creator takes over
- Multi-creator support
- Per-channel kill switch
- Simple fine-tune loop from creator feedback

---

## 6. Safety Guardrails
- AI never discusses actual in-person meetings or collects payment
- Clear hand-off language when score is high
- Creator must explicitly take over before money talk progresses
- Full conversation logs available
- Easy kill switches

---

## 7. Success Metrics
- % of conversations handled without creator involvement
- Alert → takeover conversion rate
- Time from first message to high-score alert
- Creator-reported hours saved per week

---

## 8. Reuse Strategy
Built directly on top of the existing Vespera persona-agent (Streamlit + Groq + lead scoring + conversation memory). We do not rebuild the core chat engine.
