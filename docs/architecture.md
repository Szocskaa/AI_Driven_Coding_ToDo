# Architecture

**Goal that drives every choice:** the app runs **locally only**, looks clean, and works for anyone who downloads the repo with nothing extra beyond Python and `pip install -r requirements.txt`. No hosting, no external accounts required. AI features are a bonus: they need an API key, and the app must work fully without one.

## Decisions

| Area | Choice | Why | Considered instead |
|---|---|---|---|
| Web framework | **Django 5** | Accounts, login pages, admin, forms and the ORM are built in, so F1-F9 need little custom code. | Flask / FastAPI: lighter, but auth, forms and admin would be built by hand. |
| Database | **SQLite** (Django default) | One file, zero setup, created by `migrate`. Enough for a few users on one machine. | PostgreSQL: needs a separate server, only useful for hosting (dropped). |
| Frontend | **Django templates + a small CSS file + a little vanilla JS** | No separate frontend project or build step. JS only for moving the windows and voice recording. | React/Vue: a second project, a build step, more to learn and maintain. |
| LLM | **Claude API, model `claude-haiku-5-5`** via the official `anthropic` SDK | About $0.0001 per quick-add; strong at extracting title/date/time as JSON. Key in `.env`. | Local LLM (Ollama): free but needs a big download and a strong laptop. |
| Speech to text | **Whisper, local, via `faster-whisper`** | Better accuracy (Hungarian, noise, mixed languages), audio never leaves the laptop, works in every browser. Installs with pip; FFmpeg comes bundled (PyAV). | Browser Web Speech API: easier (≈2 pts vs 5) and real-time, but Chrome/Edge only, weaker on Hungarian, and audio goes to Google/Microsoft. |
| Config / secrets | **`.env` file** read with `python-dotenv`; `.env.example` committed | Never commit keys. A missing key just hides the AI buttons. | - |
| Tests | **pytest + pytest-django** | Short tests, standard for Django. | Django's built-in `unittest` runner. |

## Component diagram

```mermaid
flowchart LR
    U[Browser<br/>HTML pages + CSS<br/>JS: move windows, record voice] -->|HTTP forms / audio upload| V

    subgraph Django app - runs on localhost
        V[Views & URLs<br/>entries app] --> F[Forms]
        V --> M[Models<br/>Entry, Tag, User]
        V --> AI[ai/llm.py<br/>quick add, brain dump,<br/>auto tags, what now]
        V --> STT[ai/speech.py<br/>Whisper transcription]
        A[Django auth<br/>login / signup] --> M
    end

    M --> DB[(SQLite<br/>db.sqlite3)]
    AI -->|HTTPS, only if API key set| C[Claude API<br/>claude-haiku-5-5]
    STT --> W[Whisper model<br/>downloaded once, cached locally]
```

## Data model (first version)

- **Entry**: `owner` (→ User), `kind` (`note` | `todo`), `title`, `body` (optional), `done` (todos only), `due_at` (optional date+time), `tags` (→ Tag, many), `created_at`, `updated_at`, `done_at` (filled in by `save()`), `deleted_at` (empty = not in the trash). Pages use `request.user.entries` with `.active()`, `.current_todos(days)`, `.archived(days)` or `.in_trash()`.
- **UserSettings**: `user` (→ User, one each), `archive_days` (0 = never), `trash_days`, `background`. No row = default settings.
- **Tag**: `owner` (→ User), `name`.
- **User**: Django's built-in user. Every query is filtered by the logged-in user (F9): views use `request.user.entries`, and set `owner` before saving a new entry. `LoginRequiredMiddleware` protects every page by default, so new views need no extra code for that.

## How the AI parts fit in

- All LLM calls live in **one module** (`ai/llm.py`). Views never talk to the API directly, so the provider can change in one place and tests can replace it with a fake.
- The LLM always returns **structured JSON** (title, kind, due date, tags). The app **shows the result for the user to confirm** before saving: the AI proposes, the user decides.
- "Tomorrow 4 p.m." needs a reference point: every request sends the current date, time and time zone (Europe/Budapest).
- Speech is a separate step: **audio → text** (`ai/speech.py`) → the same text pipeline as typed input. A1/A3 never know whether text was typed or spoken, so Whisper could be swapped out without touching them.
- **No API key, or the API is down →** AI buttons are hidden or show a friendly message; normal add/list/done keeps working.

## Repository layout

```
src/
  manage.py
  config/          Django settings, root URLs
  entries/         models, views, forms, templates, static (CSS, JS)
  ai/              llm.py, speech.py
tests/             pytest tests
requirements.txt   Django, anthropic, python-dotenv, faster-whisper, pytest, pytest-django
.env.example       ANTHROPIC_API_KEY=, WHISPER_MODEL=base
```

## Known trade-offs

- The first voice input downloads the Whisper model (`base` ≈ 140 MB) and takes a few seconds per clip on a CPU. `WHISPER_MODEL=small` is more accurate but larger and slower.
- The AI features cost a few cents in total and need the user's own API key. Everything else is free and offline.
- SQLite with one local server is not built for many simultaneous users. That is fine for "me and my friends" on one machine.
