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
- 2026-12-03: MVP = option (b): backlog ranks 1-9 plus visual design (F14), sliced into stories S0-S7. Why: a solid usable app without depending on AI; AI quick add is the first Sprint 2 story. Who: Áron Juhász.
- 2026-12-03: Team Áron Juhász + Flors. Flors owns the look and feel (S2, reviews all template/CSS changes); other stories split evenly (Áron 12 pts, Flors 10 pts + design). Why: Flors wants to own the design; even workload. Who: Áron Juhász, Flors.
- 2026-12-03: Collaborate on GitHub: one story = one branch = one pull request, reviewed by the other, merged with squash and merge; no direct commits to main. Why: makes each person's contribution visible and keeps main runnable. Who: Áron Juhász.
- 2026-12-03: S0 merged into main without a teammate review. Why: every other story depends on it and Flors was not yet set up to review; she reviews it afterwards. Who: Áron Juhász.
- 2026-12-03: Until Flors is set up, Áron's stories (S1 onward) are merged without waiting for review; Flors reviews them afterwards on GitHub. Why: keep the MVP moving on workshop day 1. Who: Áron Juhász.
- 2026-12-03: Visual style = retro 90s computer with a block progress bar (details in docs/design.md). Why: it is fun and different, and the bar shows progress at a glance. Who: the team.
- 2026-12-03: The fonts (Pixelify Sans, IBM Plex Mono) are stored in the repo instead of loaded from Google Fonts. Why: the app must work offline; their licence (OFL) allows it. Who: Flors.
- 2026-12-03: "Mark as done" moved from S4 to S2; S4 keeps only the filter. Why: the progress bar needs it to be useful. Who: Flors.
- 2026-12-03: Visual style changed to a retro desktop with separate windows for todos and notes; the block progress bar stays. Why: todos and notes are easier to tell apart. Who: the team.
- 2026-12-03: Windows can be dragged with a small script of our own (`windows.js`), so JavaScript is no longer only for voice recording. Why: it fits the desktop style, needs no library, and the app still works without it. Who: Flors.
- 2026-12-03: S2 merged into main without a recorded review. Why: the team wanted it merged right away so work could continue; Áron can review it afterwards on GitHub. Who: the team.
- 2026-12-03: S4 merged into main without a recorded review. Why: same as S2, to keep the work moving; Áron can review it afterwards on GitHub. Who: the team.
- 2026-12-04: S5 merged into main without a recorded review, like S2 and S4. Why: to keep the work moving; Áron can still review it on GitHub. Who: Flors.
- 2026-12-04: Entries from before accounts existed go to the first person who signs up. Why: nobody loses their data. Who: proposed by the AI, to be confirmed by the team in the S7 review.
- 2026-12-04: Every page needs a login by default (Django's `LoginRequiredMiddleware`); log out is in the Start menu. Why: new pages can't be left open by mistake, and the taskbar still fits on a phone. Who: proposed by the AI, to be confirmed by the team in the S7 review.
- 2026-12-04: No password rules: simple passwords are allowed. Why: the app only runs on our own computers, so easy sign-up matters more; passwords are still stored hashed. Who: Flors.
- 2026-12-04: A2 (voice input) merged into main directly, without a pull request. Why: gh CLI not set up to open PRs from Claude Code; Áron chose to merge to keep moving. Flors reviews it afterwards on main. Who: Áron Juhász.
- 2026-12-04: New story S8: Smart add moves from `todos.exe` to its own window `assistant.exe`, with a snowman. Why: the add form stays simple and the AI is easy to recognise. Who: Flors.
- 2026-12-04: Without an API key, `assistant.exe` stays visible but the snowman sleeps and there are no AI controls. Why: graders without a key still see the design, and nothing can fail. Who: proposed by the AI, accepted by Flors.
- 2026-12-04: The desktop icons (backlog, archive, calendar, settings, trash) are decoration for now. Why: they would be new features that are not in the backlog. Who: Flors.
- 2026-12-04: New story S9 (F15, value 3, 3 points): a trash to get deleted notes and todos back. Why: deleting by mistake should not lose anything. Who: idea by Áron, accepted by Flors. This replaces the S8 decision that the trash icon is only decoration.
- 2026-12-04: Deleting fills in a date (`deleted_at`) instead of using a second table. Why: one new field is enough, and restoring only empties it again. Who: Flors.
- 2026-12-04: The 30-day limit is checked when the start page or the trash is opened. Why: no background program is needed, so the app still runs from a plain download. Who: Flors.
- 2026-12-04: `trash.exe` is a page of its own, and deleting forever asks for confirmation. Why: simpler than a fourth window on the desktop, and it cannot be undone. Who: proposed by the AI, accepted by Flors.
