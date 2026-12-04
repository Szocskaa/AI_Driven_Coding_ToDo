# Company

## Venture
Notes & Todos: a local web app (Django + SQLite) for notes and todos, with AI capture: Smart add (one sentence → todo with date), brain dump (messy text → several todos) and voice input (local Whisper). Built by Áron Juhász and Flors for a university course. Users today: the team and friends.

## Stage
Working MVP, runs only locally on each user's own computer. Not sold, no hosting, no customers.

## Metrics
- AI cost per call, measured 2026-12-04 with claude-haiku-5-5 ($0.10 / $0.50 per million input / output tokens):
  - Quick add, English: 1,045 in / 48 out tokens = $0.000129
  - Quick add, Hungarian: 1,036 in / 192 out = $0.000200
  - Brain dump, 4 items: 1,083 in / 438 out = $0.000327
- Voice transcription: $0 (Whisper runs on the user's computer).
- Revenue: $0. Paying users: 0.

## Runway
Not applicable (no spending beyond the team's own API credit).

## The ask
None.

## Documents
- Pricing: `docs/business/pricing.md`
