# Reddit post — paste as-is

Written December 5, 2026. Not submitted. There is no Reddit connector on this session. The operator pastes it.

## Where

Primary: https://www.reddit.com/r/SideProject/

Do not lead r/sidehustle with "need help building." The Dec 2 Phase 1 brief already got read that way.

## Title

Working demo: an AI inbox that only escalates leads worth a reply

## Body

I got tired of "AI concierge" posts that are a README and a promise. This one has a demo.

Velvet Gate reads inbound chats for a high-ticket creator, answers in her voice, scores whether the person is actually trying to book, and only flags the ones worth closing.

Try it, no login:

- Chat + dashboard: https://velvet-gate-dashboard.streamlit.app/
- Creator onboarding: https://velvet-gate-questionare.streamlit.app/

Hit **Simulate High Lead**, then **Simulate Freebie Bum**. Open the dashboard and hit **Take Over** on the high one.

Repo: https://github.com/bstrickland415/velvet-gate

What is real:

- Speaks as the creator, not as a bot talking about her
- Scores every message
- One-click takeover
- Public code, tests, dark UI

What is not real yet:

- No paying users
- No real creator profile loaded. The demo persona is a sample
- Telegram is wired. The README says live. I am not calling it live until there is a visible sent, skipped, or failed result
- No open issues yet. The useful small PRs are: upload an onboarding JSON into the live app, score the whole conversation instead of the last line, and show the last Telegram alert status

I am not looking for a cofounder, a pitch deck review, or someone to hop on a call about the vision.

I am looking for operators who live in booking DMs and will tell me where the scoring is dumb, and for small PRs on the three things above.

Roast the demo. The links work or they don't.
