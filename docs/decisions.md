# Team decisions

One line per decision: date, decision, why, who.

- 2026-12-03: Ran `bmad setup` (BMAD 7.1.0) with default answers: repo_topology = monorepo, no design system, output folder `_bmad-output/`. Why: single local repo, defaults recommended by the handout. Who: setup owner.
- 2026-12-03: BMAD output_folder set to `docs/` instead of `_bmad-output/`. Why: the handout grades documents in docs/, so keep one place for everything. Who: Áron Juhász.
- 2026-12-03: Backlog of 18 features rated (value 1-5, story points with anchor "Add an entry = 2") and ranked: must-haves first, then value/points, dependencies respected. Why: handout step 1. Who: Áron Juhász.
- 2026-12-03: Split "Google login + accessible anywhere" into accounts / Google sign-in / hosting, and "smart capture" into A1/A2/A3. Why: items above 8 points or not estimable must be split. Who: Áron Juhász.
- 2026-12-03: The app has two entry types, notes and todos; display name still open. Why: the assignment is "Notes & Todos". Who: Áron Juhász.
- 2026-12-03: App runs locally only and must work from a plain download (Python + pip install, no extra accounts). Why: no hosting needed; anyone can run it. Who: Áron Juhász.
- 2026-12-03: Dropped F11 (Google sign-in) and F12 (hosting). Why: both conflict with local-only / no extra accounts. Who: Áron Juhász.
- 2026-12-03: Stack: Django 5 + SQLite + Django templates; tests with pytest-django. Why: easiest to set up, auth and admin built in, zero DB setup. Who: Áron Juhász.
- 2026-12-03: LLM = Claude API (claude-haiku-5-5), key in .env; app fully works without a key. Why: very cheap and accurate; graders may not have a key. Who: Áron Juhász.
- 2026-12-03: Speech-to-text = local Whisper (faster-whisper) instead of the browser Web Speech API; A2 re-estimated 3 -> 5 points. Why: better accuracy for Hungarian and mixed languages, private, works in every browser. Who: Áron Juhász.
