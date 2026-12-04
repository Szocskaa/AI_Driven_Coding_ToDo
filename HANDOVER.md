# Handover for Flors

Hi Flors! This file gets you from zero to working on the project, and explains how we split and share the work on GitHub so it's clear who did what.

> Written on 2026-12-03, before the first app code. For the current state, see `docs/stories.md` and `docs/backlog.md`.

## 1. Where the project stands

Planning (handout steps 1-3) is done; no app code exists yet.

| Done | Where |
|---|---|
| Tools + BMAD set up (`bmad setup` already ran: **don't run it again**) | `_bmad/`, `.agents/skills/` |
| Backlog: 19 features rated (value 1-5, story points) and ranked | `docs/backlog.md` |
| Architecture: Django + SQLite + Django templates, Claude API for AI, local Whisper for voice | `docs/architecture.md` |
| MVP = backlog ranks 1-9 + visual design, sliced into 8 stories with owners | `docs/stories.md` |
| Every decision so far, one line each | `docs/decisions.md` |

Key decisions you should know:
- The app runs **locally only** and must work for anyone who downloads the repo (Python + `pip install`, nothing else). No hosting, no Google login.
- AI features (Sprint 2) need an API key in `.env`; without one the app still works, the AI buttons are just hidden.
- The AI proposes, we decide. When an AI suggestion is wrong and you change it, write it down (see section 6).

## 2. Your part

You own **the look and feel of the whole app**, plus an even share of the other work:

| Story | What | Points |
|---|---|:-:|
| **S2** | Base layout and styles: header, messages, one local CSS file, mobile-friendly, `docs/design.md` | 3 |
| **S4** | Mark done (and undo) + filter All / Open / Done | 2 |
| **S5** | Edit and delete an entry | 2 |
| **S7** | Sign up / log in / log out; users only see their own entries | 3 |

Áron does S0 (skeleton), S1 (model), S3 (add + list), S6 (notes vs todos, due dates). Acceptance criteria for all of them are in `docs/stories.md`.

**Order:** Áron builds S0 first. Once it's merged, you start **S2** while he does S1. Then S3, then everyone works in parallel on the rest.

Since you own the design, please also **review every pull request that changes a template or CSS**, even Áron's.

## 3. Set up your machine (once)

1. Áron adds you as a collaborator on the GitHub repo. Accept the invitation in the email from GitHub.
2. Clone and create the virtual environment:
   ```bash
   git clone https://github.com/Szocskaa/AI_Driven_Coding_ToDo.git
   cd AI_Driven_Coding_ToDo
   python -m venv .venv
   .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
   ```
3. Once S0 is merged: `pip install -r requirements.txt`, `python src/manage.py migrate`, `python src/manage.py runserver`, open http://127.0.0.1:8000. `pytest` runs the tests.
4. **Make GitHub credit your commits to you.** Set your name and the **email address of your GitHub account** (otherwise your commits won't show on your profile):
   ```bash
   git config user.name "Your Name"
   git config user.email "the-email-on-your-github-account@example.com"
   ```
5. Open the folder in VS Code. Claude Code reads `CLAUDE.md` / `AGENTS.md` automatically, so it already knows the stack, the rules and where the docs are. In Copilot Chat, `bmad help` should answer.

## 4. How we work together on GitHub

Each story follows the same loop. This is what makes our individual work visible on GitHub (branches, pull requests, reviews and commits all carry our names).

```bash
git switch main
git pull                                  # always start from the latest main
git switch -c story/s2-look-and-feel      # one branch per story (name is in docs/stories.md)
# ... work, test, commit small steps with clear messages ...
git add -A
git commit -m "S2: add base layout and stylesheet"
git push -u origin story/s2-look-and-feel
```

Then on GitHub:
1. **Open a pull request** into `main`, titled like `S2: Look and feel`. In the description, list the story's acceptance criteria as a checklist and tick what's done.
2. **Request a review** from the other person. The reviewer reads the diff, runs the app locally (`git fetch` then `git switch story/...`), and approves or comments.
3. **Merge** with **"Squash and merge"** after approval. Each story then shows up on `main` as one clean commit with its author's name. Delete the branch afterwards.
4. Update the story's **Status** in `docs/stories.md` in the same pull request.

Rules:
- **Never commit directly to `main`.** `main` must always run.
- Keep pull requests to one story; small is easy to review.
- If we pair on something, add this as the last line of the commit message so both of us get credit:
  `Co-authored-by: Name <github-email@example.com>`
- `models.py` is shared by S1, S6 and S7. Whoever merges second pulls `main`, deletes their own new migration file and runs `python src/manage.py makemigrations` again.
- Never commit `.env`, `.venv/` or `db.sqlite3` (already in `.gitignore`).

## 5. Working with Claude Code / BMAD

- **Fresh chat per story.** Start with something like: *"Read HANDOVER.md and docs/stories.md. Implement S2 on a new branch story/s2-look-and-feel. Show me the plan first."*
- **Read every diff** before committing, and run the app.
- For design ideas, the BMAD UX designer (Sally) can help: in Copilot Chat type `bmad-agent-ux-designer` and ask for a quick design direction for a simple notes & todos app.
- For review, `bmad-code-review` gives an independent check of a branch or pull request.

## 6. Documentation each of us owes (from the handout)

- `docs/ai-reflection.md`: **each of us writes our own section**: where AI output was accepted, changed or rejected, and why. Keep notes as you go; it's much easier than remembering at the end.
- `docs/decisions.md`: one line per team decision (date, decision, why, who).
- `docs/testing.md`, `docs/retro.md`: we write these together after Sprint 1.

Submission: Fri 18 Dec 2026, 23:59 on Moodle. One of us submits the repo link and names both team members.
