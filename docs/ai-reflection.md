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

I used an AI chat to sketch designs and write prompts, and Claude Code to plan and write the code.

| Where | AI proposed | What I did | Why |
|---|---|---|---|
| Design: style | A "clean and calm" look | **Rejected**: we chose a 90s computer | The first sketches looked boring and generic. We compared more than 20 and liked the progress bar made of blocks most: you see at a glance how much is done. |
| Design: windows | One window for everything (first version) | **Changed**: two windows, `todos.exe` and `notes.txt` | Todos and notes are easier to tell apart. |
| Design: moving windows | Windows in a fixed place | **Changed**: I asked if they could move, and now you can drag them | It fits the old desktop style. |
| Design: clock | A clock that only updates when the page reloads | **Rejected**: no clock | We had asked for the time, but I decided to leave it out. |
| Fonts | Store the fonts in the project instead of using Google Fonts, as I had asked | **Accepted** | The app must work without internet. |
| Stories | Move "mark as done" from S4 to S2 | **Accepted** | Without it the progress bar would never move. |
| Accounts | Django's normal password rules | **Changed**: simple passwords are allowed | The app only runs on our own computers. |
| Workflow | Wait for Áron's review before merging | **Not followed** | All my pull requests were merged without a recorded review, which broke our own rule. |
| Trash | A page of its own, and a question before deleting forever | **Accepted** | Deleting forever cannot be undone. |
| Archive | A "Reopen" button, which I had not asked for | **Accepted** | Without it, a todo marked by mistake could not come back. |
| Night mode | Stars on a dark background, as I had asked | **Changed**: plain dark blue with soft dots | When I saw my own idea on the screen, I found it tacky. |
| Calendar | A list of days instead of a month grid | **Accepted** | It is easier to read on a phone. |
| Setup | Help with Git, Node, uv, the virtual environment and terminal errors | **Accepted** | I am a beginner, and it helped me understand the errors. |

**What I can explain, and what I can't yet**
- **Progress bar:** the app counts all todos and the ones that are done, calculates done / total * 100, and uses that to decide how many blocks to paint. With no todos it stays empty.
- **Migrations:** instructions for how to create or change the tables in the database.
- **Adding an entry:** the form sends the text to the server, which creates a new entry and saves it in the database.
- **Still difficult:** how the filter works, and the JavaScript that moves the windows. I asked the AI to explain both in Spanish, but I could not explain them alone yet.

**What I learned so far**
- We decide, the AI proposes. For the design, we asked Claude Code to explain its plan and wait for our "yes" before changing code.
- Passing tests do not mean it looks right. All tests passed, but in the pixel font "50%" looked like "80%". Claude Code found this in a screenshot and fixed it.
- Clear prompts with exact colours, fonts and rules gave results much closer to what we wanted.
