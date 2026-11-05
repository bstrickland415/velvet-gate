# Velvet Gate — Technical Architecture

## High-Level Diagram

```
┌─────────────────────────────────────────────────────┐
│                 Creator Dashboard                    │
│         (Streamlit first, later optional Next.js)   │
└────────────────────────────┬──────────────────────────┘
                           │
┌────────────────────────────┴──────────────────────────┐
│                   Velvet Gate Core                   │
│  • Persona Engine (per creator)                      │
│  • Conversation Memory (short + regulars)            │
│  • Lead Scoring Engine                               │
│  • Alert Router (Telegram / push)                    │
│  • Content Helper                                    │
└──────────┬──────────────────┬──────────────────────┘
           │                  │
┌──────────┴────────┐  ┌──────┴──────────┐  ┌─────────┴────────┐
│  Reddit Adapter   │  │ Telegram Adapter│  │ Future Social    │
│  (DMs + posts)    │  │ (primary alert  │  │ Adapters         │
│                   │  │  + chat)        │  │                  │
└───────────────────┘  └─────────────────┘  └─────────────────┘
```

## Core Components

### 1. Persona Engine
- Stores creator voice profile, boundaries, rate language, soft-close patterns
- Loads the correct persona for every conversation
- Supports simple feedback loop (good/bad reply marking)

### 2. Lead Scoring Engine
Rule-based first (reliable), with optional LLM judge later.
Signals:
- Money language
- Seriousness / consistency
- Returning user flag
- Response quality

Outputs tier: Low / Medium / High

### 3. Conversation Memory
- Short-term: current thread
- Long-term: regulars store (previous high-spenders)

### 4. Alert Router
- Primary: Telegram bot
- Payload: lead score, summary, last few messages, one-click takeover link

### 5. Channel Adapters
- Reddit: DM polling + post monitoring
- Telegram: both chat handling and alert delivery
- Future: X / Instagram via available methods

### 6. Creator Dashboard
Built by extending the existing Vespera Streamlit app.

## Tech Choices (Reuse First)

| Layer              | Choice                          | Reason                          |
|--------------------|---------------------------------|---------------------------------|
| Chat + Scoring     | Existing Vespera agent          | Already working                 |
| LLM                | Groq (upgrade path later)       | Fast + free tier friendly       |
| Frontend           | Streamlit first                 | Fast iteration                  |
| Alerts             | Telegram Bot API                | Reliable + easy                 |
| Memory             | In-memory + simple persistent   | Can upgrade to Qdrant later     |
| Repo base          | Fork of persona-agent           | Maximum reuse                   |

## Safety Layer
- Hard-coded refusal patterns for payment collection and in-person logistics
- Forced escalation language when score is High
- Full audit log of every AI message
- Per-creator and per-channel kill switches
