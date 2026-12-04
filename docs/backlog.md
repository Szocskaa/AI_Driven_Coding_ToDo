# Backlog

**Target users:** me and my friends. Each person has their own notes and todos; shared lists may come later.
**Entry types:** *notes* (free text, no "done") and *todos* (can be marked done, can have a due date). The app's display name is still open (working idea: "Ideas & Deliverables").

**Scales**
- **Value (1-5):** how much a user would miss the feature (5 = the app is useless without it).
- **Story points (1, 2, 3, 5, 8, 13):** effort relative to the anchor *Add an entry = 2*. Anything above 8 is split.
- **Ranking rule:** (1) the handout's must-haves first, (2) then by value ÷ points, (3) a feature never ranks above something it depends on.

| Rank | ID | Feature | Value | Points | Value/Pts | Depends on | Status |
|---:|---|---|:-:|:-:|:-:|---|---|
| 1 | F1 | Persistent storage (database) | 5 | 2 | 2.5 | - | done (S1) |
| 2 | F2 | Add an entry | 5 | 2 | 2.5 | F1 | done (S3) |
| 3 | F3 | List entries, shown automatically on start | 5 | 1 | 5.0 | F1 | done (S3) |
| 4 | F4 | Mark a todo as done | 5 | 1 | 5.0 | F2 | done (S2, PR #1) |
| 5 | F5 | Filter open / done | 3 | 1 | 3.0 | F4 | done (S4, PR #2) |
| 6 | F6 | Edit and delete an entry | 4 | 2 | 2.0 | F2 | done (S5, PR #3) |
| 7 | F7 | Due date and time on todos | 4 | 2 | 2.0 | F2 | done (S6) |
| 8 | F8 | Notes as a second entry type | 4 | 3 | 1.3 | F2 | done (S6) |
| 9 | F9 | User accounts: each user sees only their own entries | 4 | 3 | 1.3 | F1 | done (S7, PR #6) |
| 10 | A1 | AI quick add: "shopping tomorrow 4pm" → title + date + time | 5 | 5 | 1.0 | F7 | done (PR #4) |
| 11 | A3 | AI brain dump: one messy text → several todos | 4 | 3 | 1.3 | A1 | done (PR #5) |
| 12 | A2 | Voice input: speech → transcript (local Whisper) → A1/A3 | 4 | 5 | 0.8 | A1 | done |
| 13 | F10 | Tags on entries (manual) | 3 | 2 | 1.5 | F2 | not done: F15-F17 were built first |
| 14 | A5 | AI automatic tags | 3 | 3 | 1.0 | F10 | not done: needs F10 |
| 15 | A8 | AI "What should I do now?" (picks a todo for the time I have) | 3 | 3 | 1.0 | F7 | not done: F15-F17 were built first |
| 16 | F11 | Sign in with Google | 3 | 5 | 0.6 | F9 | dropped: needs Google Cloud credentials, breaks "runs from a plain download" |
| 17 | F12 | Host the app on the internet | 3 | 8 | 0.4 | F9 | dropped: app is local-only by decision |
| 18 | F13 | Shared todos between friends | 2 | 8 | 0.25 | F9 | not done: low value for 8 points |
| MVP | F14 | Clean, consistent visual design (layout, styles, mobile-friendly) | 4 | 3 | 1.3 | F2 | done (S2 and S8, PR #1 and #8) |
| after MVP | F15 | Trash: get deleted notes and todos back for 30 days | 3 | 3 | 1.0 | F6 | done (S9, PR #9) |
| after MVP | F16 | Archive for done todos, and settings (clean-up times, day or night desktop) | 3 | 5 | 0.6 | F4, F15 | done (S10, PR #10) |
| after MVP | F17 | Calendar: open todos with a due date, day by day | 3 | 2 | 1.5 | F7 | done (S11, PR #11) |

F15 (idea: Áron), F16 and F17 were added on 2026-12-04, after the MVP.

F14 was added on 2026-12-03 when the team decided the app must "look nice". It is part of the MVP (see docs/stories.md).

**Splits made**
- "Log in with Google, viewable from anywhere" was one wish but not estimable → split into F9 (accounts), F11 (Google sign-in), F12 (hosting).
- "Smart capture" (A1 + A2 + A3 together, ~11 points) is above 8 → kept as one theme, split into three stories that build on each other.
- "Auto tags" needs tags to exist first → split into F10 (manual tags) and A5 (AI fills them in).

**Changes after architecture (2026-12-03)**
- A2 re-estimated 3 → 5 points: local Whisper instead of the browser's speech API (recording + upload + model on the server).
- F11 and F12 dropped: the app runs only locally and must work from a plain download with no extra accounts.

**Final status (2026-12-04)**
- **Done (16 of 22):** F1-F9, F14, A1-A3 and F15-F17. This includes every must-have of the assignment.
- **Partly done:** none.
- **Not done (4):** F10, A5, A8 and F13. After the MVP and A1-A3 we built F15-F17 (trash, archive and settings, calendar) first. F13 has a low value for a lot of work. They are ideas for a next version.
- **Dropped (2):** F11 and F12, because the app must run from a plain download.
