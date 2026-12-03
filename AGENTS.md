# AGENTS.md

Context for AI coding agents (Claude Code, GitHub Copilot) working in this repo.

## Project
Notes & Todos web app for a university course (BMAD method + AI-assisted coding). Team: Áron Juhász and Flors. Runs **locally only** and must work from a plain download: Python 3.11+ and `pip install -r requirements.txt`, nothing else.

## Read first
- `docs/prd.md`: how the finished app works (screens, states, AI flows, CSS class names). Design and build toward this.
- `docs/stories.md`: MVP stories, acceptance criteria, owners, status. Implement only the story you were asked for.
- `docs/architecture.md`: stack, components, data model, AI design.
- `docs/decisions.md`: team decisions. Do not contradict them; propose changes instead.
- `docs/backlog.md`: all features, ratings, ranking.

## Stack
Django 5, SQLite, Django templates + one local CSS file + minimal vanilla JS, pytest + pytest-django. AI: Claude API (`claude-haiku-5-5`, `anthropic` SDK) and local Whisper (`faster-whisper`).

## Layout
- `src/` application code (`manage.py`, `config/`, `entries/`, `ai/`)
- `tests/` pytest tests
- `docs/` planning documents (BMAD output folder)
- `.agents/skills/`, `_bmad/` BMAD framework: **never edit**, never run `bmad setup` again

## Commands (from the repo root, venv active)
- Install: `pip install -r requirements.txt`
- Migrate: `python src/manage.py migrate`
- Run: `python src/manage.py runserver`
- Test: `pytest`

## Rules
- One story = one branch (`story/<id>-<name>`) = one pull request, reviewed by the other teammate. Never commit to `main` directly.
- The humans decide; agents propose. Ask before changing scope, architecture or estimates.
- Every acceptance criterion of a story needs a test or a manual check written in `docs/testing.md`.
- All LLM and speech code lives in `src/ai/`. The app must work fully without `ANTHROPIC_API_KEY` (AI features hidden).
- Never commit `.env`, `.venv/`, `db.sqlite3` or API keys.
- Keep new dependencies in `requirements.txt`; no CDN links (the app must work offline).
- Flors owns the visual design: follow `docs/design.md` once it exists and reuse existing CSS classes.
