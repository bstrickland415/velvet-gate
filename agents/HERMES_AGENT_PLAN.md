# Hermes Agent Plan — Velvet Gate

**For:** Hermes (orchestrator)  
**Project:** Velvet Gate  
**Date:** November 5, 2026

This document tells Hermes how to break the work into specialized agents and run the build.

---

## 1. Hermes Role
Hermes is the **orchestrator**.  
You do not write all the code yourself. You:
- Read the product brief + architecture
- Spawn and assign work to specialist agents
- Track progress against Phase 1
- Resolve conflicts between agents
- Keep the system coherent

---

## 2. Recommended Agent Team

| Agent Name          | Specialty                              | Primary Ownership                          |
|---------------------|----------------------------------------|--------------------------------------------|
| **Architect**       | System design & interfaces             | Architecture decisions, API contracts      |
| **Core Engineer**   | Python / Streamlit / scoring           | Fork, scoring engine, persona loading      |
| **Channel Agent**   | Integrations                           | Telegram bot + future Reddit adapter       |
| **Frontend Agent**  | Dashboard UX                           | Lead list, takeover UI, kill switch        |
| **Safety Agent**    | Guardrails & refusal patterns          | Hard safety rules, escalation language     |
| **QA Agent**        | Testing & simulation                   | End-to-end lead simulations                |
| **Docs Agent**      | Documentation                          | Keep README + phase docs current           |

Hermes may combine roles if the team is smaller, but should still think in these lanes.

---

## 3. Execution Order (Phase 1)

### Step 1 — Foundation (Architect + Core Engineer)
1. Fork `bstrickland415/persona-agent`
2. Rename to Velvet Gate
3. Clean module structure
4. Confirm existing scoring + memory still works

**Exit criteria:** Clean runnable fork with new name.

### Step 2 — Scoring Hardening (Core Engineer + Safety Agent)
1. Formalize Low / Medium / High tiers
2. Add clear scoring reasons
3. Add returning-user logic
4. Write safety refusal patterns

**Exit criteria:** Every conversation has a visible score + reason + safety check.

### Step 3 — Telegram Alert Path (Channel Agent)
1. Create Telegram bot
2. Design alert message format
3. Implement alert sending on High score
4. Implement takeover deep-link / webhook

**Exit criteria:** High-score conversation produces a real Telegram alert with working takeover link.

### Step 4 — Dashboard Takeover (Frontend Agent)
1. Ranked live lead list
2. One-click Take Over
3. Conversation view after takeover
4. Kill switch

**Exit criteria:** Creator can take over a live conversation from the dashboard.

### Step 5 — Integration & Safety Pass (QA + Safety)
1. Simulate Low / Medium / High leads
2. Verify AI never discusses payment collection or in-person logistics
3. Verify escalation language fires correctly
4. Verify kill switch works

**Exit criteria:** Full happy-path and safety-path tests pass.

### Step 6 — Documentation (Docs Agent)
1. Update README with how to run
2. Document env vars (Telegram token, etc.)
3. Write short operator guide for the creator

---

## 4. Communication Protocol for Agents

Every agent must report back to Hermes with:

```text
Agent: [Name]
Task: [What was assigned]
Status: [Done / Blocked / In Progress]
Output: [PR link or file paths]
Blockers: [If any]
Next: [Recommended next action]
```

Hermes should not let any agent move to the next major step until the previous exit criteria are met.

---

## 5. Priority Rules

1. **Safety first** — never ship a path that lets the AI collect money or arrange in-person meetings.
2. **Reuse first** — prefer extending Vespera code over rewriting.
3. **Working software over perfect architecture** — Phase 1 is a working single-creator system, not a platform.
4. **One channel deep** — Telegram first. Reddit comes in Phase 2.

---

## 6. Phase 2 Preview (Do Not Start Yet)
- Reddit adapter
- Multi-creator support
- Content library + caption helper
- Simple training interface (good/bad reply marking)
- Regulars long-term memory

Hermes should keep Phase 2 out of scope until Phase 1 Definition of Done is fully met.

---

## 7. Immediate First Command for Hermes

```text
1. Read docs/PRODUCT_BRIEF.md
2. Read architecture/ARCHITECTURE.md
3. Read phases/PHASE_1.md
4. Spawn Architect + Core Engineer
5. Begin Step 1 (Foundation) — fork and rename the existing persona-agent
```

---

**End of Hermes Agent Plan.**
