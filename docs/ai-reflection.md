# AI reflection

Each team member: where AI output was **accepted**, **changed** or **rejected**, and why. Tools used: Claude Code (VS Code) with the BMAD skills, GitHub Copilot.

## Áron Juhász

*First notes, checkpoint day 1 (3 Dec 2026). To be completed after Sprint 2.*

| Where | AI proposed | What I did | Why |
|---|---|---|---|
| Tool setup | Install the missing `uv`, create the venv, init git | **Accepted** | Matched the handout; checked versions myself. |
| BMAD setup | Default answers; planning output in `_bmad-output/` | **Changed**: output folder set to `docs/` | The handout grades documents in `docs/`; one place for everything. |
| Requirements | Split "Google login + use from anywhere" into accounts / Google sign-in / hosting | **Accepted**, later **dropped** Google sign-in and hosting | Splitting made it estimable; then I decided the app is local-only and must run from a plain download. |
| AI feature ideas | Nine ideas (quick add, voice, brain dump, tags, priorities…) | **Picked** A1, A2, A3, A5, A8; rejected the rest | Chose the ones that help capture todos quickly. |
| Architecture | Django + SQLite + templates; Claude Haiku for AI | **Accepted** | Easiest to run anywhere; accounts and admin built in. |
| Speech to text | Recommended the browser Web Speech API (easier, 2 pts) | **Rejected**: chose local Whisper (5 pts) | Better for Hungarian and mixed languages, private, works in every browser. |
| Claude API | - | Learned a Pro subscription does **not** include API access | Need a separate Console account and credit for the AI features. |
| Decision log | Wrote my git username ("ABKO47") as author | **Changed** to my real name | Documents must show who decided. |
| Workflow | Wait for Flors's review before merging each story | **Overrode**: merged S0, S1, S3, S6 without review, logged in decisions | Everything depended on S0 and she was not set up yet; reviews happen afterwards. |
| Code: skeleton | Django 5.2 (not 6), because Python 3.11 | **Accepted** | Django 6 needs Python 3.12. |
| Code: tests | When S3 made the start page use the database, an S0 test broke; AI fixed the test, not the app | **Accepted** after reading the diff | The test was missing database access; the app was right. |
| Git push | Tried to delete my stored GitHub login | **Blocked** by Claude Code's permission check; I removed it myself in Windows Credential Manager | Credentials are mine to change. |

**What I learned so far**
- The AI is fast at producing documents and code, but the useful part was deciding: scope (local only), trade-offs (Whisper vs browser), and when to break our own rules.
- Writing decisions down as one line each made it easy to explain the project to Flors and to her Claude Code.
- I need to read diffs, not only test results: a passing test can be "fixed" in the wrong place.

## Flors

*To be written by Flors.*

| Where | AI proposed | What I did | Why |
|---|---|---|---|
| | | | |
