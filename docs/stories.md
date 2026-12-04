# Stories and task division

**Team:** Áron Juhász, Flors. **MVP = option (b):** backlog ranks 1-9 plus the visual design (F14). Everything else is Sprint 2.
**Split:** Flors owns the look and feel of the whole app (and reviews every template); the other work is split evenly by story points (Áron 12 pts, Flors 10 pts + design ownership).
**Rule:** one story = one branch = one pull request, reviewed by the other person before merge.

## MVP stories (S0-S7) and later additions (S8-S11)

| ID | Story | Backlog | Pts | Owner | Branch | Status |
|---|---|---|:-:|---|---|---|
| S0 | Project skeleton | - | 2 | Áron | `story/s0-skeleton` | done (merged without review, see decisions) |
| S1 | Entry model, saved in the database | F1 | 2 | Áron | `story/s1-entry-model` | done (merged without review) |
| S2 | Look and feel: base layout and styles | F14, F4 | 3 | Flors | `story/s2-look-and-feel` | done (PR #1) |
| S3 | Add an entry and list entries on start | F2, F3 | 3 | Áron | `story/s3-add-and-list` | done (merged without review) |
| S4 | Filter open/done (mark done moved to S2) | F5 | 2 | Flors | `story/s4-done-and-filter` | done (PR #2) |
| S5 | Edit and delete an entry | F6 | 2 | Flors | `story/s5-edit-delete` | done (PR #3) |
| S6 | Notes vs todos, due dates | F7, F8 | 5 | Áron | `story/s6-notes-due-dates` | done (merged without review) |
| S7 | User accounts: each user sees only their own entries | F9 | 3 | Flors | `story/s7-accounts` | done (PR #6) |
| S8 | Final design: assistant window, labels, note cards, icons | F14 | - | Flors | `story/s8-final-ui` | done (PR #8) |
| S9 | Trash: restore deleted notes and todos | F15 | 3 | Flors (idea: Áron) | `story/s9-trash` | done (PR #9) |
| S10 | Archive for done todos, and settings | F16 | 5 | Flors | `story/s10-archive-settings` | done (PR #10, merged without review) |
| S11 | Calendar: open todos day by day | F17 | 2 | Flors | `story/s11-calendar` | done (PR #11, merged without review) |

**Order:** S0 first (everything depends on it) → S1 and S2 in parallel → S3 → S4, S5, S6, S7 in parallel.
**Watch out:** S1, S6 and S7 all change `models.py` and create migrations. Whoever merges second pulls `main`, deletes their own new migration file and runs `makemigrations` again.

## Acceptance criteria ("done when")

**S0 Project skeleton** (Áron)
- After `pip install -r requirements.txt`, `python src/manage.py migrate` and `python src/manage.py runserver`, a start page opens at http://127.0.0.1:8000.
- `pytest` runs from the repo root and passes (at least one smoke test).
- README explains: create venv, install, migrate, run server, run tests.
- `.env.example` exists, and the app starts without any `.env` file.
- A plain `base.html` exists that all pages extend (S2 styles it).

**S1 Entry model** (Áron)
- An `Entry` has a title, a done flag and created/updated timestamps; the migration is committed.
- Entries can be created in the Django admin, and are still there after restarting the server.
- A test creates an entry and reads it back.

**S2 Look and feel** (Flors)
- Every page extends `base.html`: desktop background, area for windows, area for success/error messages, taskbar.
- Todos and notes have separate windows (`todos.exe`, `notes.txt`), each with its own add form and list.
- On big screens the windows can be dragged and keep their place after a reload; on phones they are below each other.
- One local CSS file (no CDN, works offline) defines colours, fonts, buttons and form fields; all pages use it.
- Pages are readable and usable at phone width (375 px) and on a laptop.
- An empty list shows a friendly "nothing here yet" message.
- The chosen colours and fonts are written down in a short `docs/design.md`.
- A progress bar of 20 blocks shows the percentage of todos that are done; notes don't count, and with no todos it is empty.
- Moved here from S4, because the progress bar needs it:
  - Each todo has a button to mark it done (and to undo); it uses POST, not a link.
  - Done todos look visibly different (struck through, grey, "DONE" label).
- Tests cover the progress bar, marking done/undone and the two windows.

**S3 Add and list** (Áron)
- The start page shows a form to add an entry and, below it, all saved entries, newest first, with no extra click.
- Submitting an empty title shows an error and saves nothing.
- After adding, the new entry appears at the top of the list.
- Tests cover adding, the empty-title error, and the list order.

**S4 Filter** (Flors)
- Filter All / Open / Done; the choice is in the URL (`?status=open`) so reloading keeps it.
- The filter stays the same after adding or marking a todo; the progress bar always counts all todos.
- Tests cover each filter.

**S5 Edit and delete** (Flors)
- An edit page opens with the current values filled in; saving updates the entry.
- Delete asks for confirmation and uses POST.
- Tests cover edit and delete.

**S6 Notes vs todos, due dates** (Áron)
- When adding, the user chooses *note* or *todo* (since S2: by using the notes or the todos window); notes have no done button.
- Todos can have an optional due date and time; overdue open todos are highlighted.
- Existing entries become todos after the migration.
- Tests cover both kinds, the optional due date and the overdue rule.

**S7 User accounts** (Flors)
- Sign up, log in and log out pages, styled like the rest of the app.
- Logged-out visitors are sent to the login page.
- Every entry belongs to a user; users only see and change their own (someone else's entry gives 404).
- Entries from before accounts existed go to the first person who signs up.
- Tests cover sign-up, login redirect, and that user A cannot see or edit user B's entry.

**S8 Final design** (Flors, added on 2026-12-04, after the MVP; not estimated)
- `todos.exe`: wide add field with only Add and a microphone next to it; due dates are yellow labels (red when overdue), DONE is green, edit and delete are small buttons.
- `assistant.exe`: a pixel snowman, a text field, Smart add and a microphone. The AI suggestions appear here. Without an API key the snowman sleeps and there are no buttons.
- `notes.txt`: every note is a card of ruled paper.
- Desktop icons backlog, archive, calendar, settings and trash are decoration only (the trash works since S9, archive and settings since S10, the calendar since S11; S10 removed backlog). The taskbar has a button for `assistant.exe`.
- Everything that worked before still works, also at 375 px.

**S9 Trash** (Flors, idea: Áron; added on 2026-12-04, after the MVP)
- Delete moves a note or todo to the trash (`deleted_at` is filled in). It is no longer shown in its window, does not count in the progress bar and cannot be edited.
- The trash icon, or "Trash" in the Start menu on phones, opens `trash.exe`: a table with name, type, date of deletion and days left.
- Restore puts the entry back unchanged. Delete and "Empty trash" delete forever, after a confirmation.
- Entries are deleted forever after 30 days in the trash; this is checked when the start page or the trash is opened.
- The red circle on the icon shows how many entries are in the trash. Users only see and change their own trash.
- Tests cover deleting, restoring, emptying the trash and the 30-day limit.

**S10 Archive and settings** (Flors, added on 2026-12-04, after the MVP)
- Marking a todo as done saves the date (`done_at`); marking it as open again removes it. Todos that were already done get the date of their last change.
- Todos that were done 3 days ago or earlier are no longer in `todos.exe` but in `archive.exe`, with a DONE label, the name and the date. "Reopen" brings them back.
- Done todos in `todos.exe` show "auto-archives in N days". The progress bar only counts the todos in `todos.exe`.
- `settings.exe`: archive after 3 days, 7 days or never; empty the trash after 30 or 7 days; day or night desktop. The backlog icon is removed. OK saves, Cancel changes nothing.
- Settings are saved in the database, separately for each user.
- Both windows open with their desktop icon, or from the Start menu on phones.
- Tests cover the archive after some days and the saved settings.

**S11 Calendar** (Flors, added on 2026-12-04, after the MVP)
- The calendar icon, or "Calendar" in the Start menu on phones, opens `calendar.exe`.
- It lists the open todos with a due date, the earliest first, under a heading for each day (TODAY, TOMORROW, then the date). Overdue todos are together at the top.
- Done and deleted todos, todos without a date and notes are not shown.
- A click on a todo opens its edit page.
- Tests cover the groups, the order and what is not shown.

## Sprint 2 (after the MVP is merged)

Plan: A1 AI quick add → A3 brain dump → A2 voice (Whisper) → F10 tags → A5 AI tags → A8 "what now". A1, A3 and A2 are done. F10, A5 and A8 were not started (see `docs/backlog.md`).

| ID | Story | Backlog | Pts | Owner | Branch | Status |
|---|---|---|:-:|---|---|---|
| A1 | AI quick add: free text → proposed title, type, due date; user confirms | A1 | 5 | Áron | `story/a1-ai-quick-add` | done (PR #4) |
| A3 | AI brain dump: one text → several proposed entries to tick and save | A3 | 3 | Áron | `story/a3-brain-dump` (builds on A1) | done (PR #5) |
| A2 | Voice input: speak → local Whisper → text in the add field | A2 | 5 | Áron | `story/a2-voice-input` (builds on A3) | done (merged without PR, see decisions) |

**A1 acceptance criteria**
- With an API key in `.env`, a Smart add button appears (since S8 in `assistant.exe`); without a key it is hidden and everything else works.
- "I have to go shopping tomorrow at 4 p.m." becomes a proposal: todo, title "Go shopping", due tomorrow 16:00.
- Nothing is saved until the user presses Save; every field can be changed first, or the proposal discarded.
- If the AI fails (no internet, bad key), a clear message appears and the typed text is kept.
- Automated tests never call the real API (fakes); one optional live test runs with `RUN_LIVE_AI=1`.

**A3 acceptance criteria**
- The same Smart add button: if the AI finds several things in the text, a list appears instead of a single card.
- "dentist monday 10am, buy present for Anna, idea: pizza night" becomes 3 rows: two todos (one due Monday 10:00) and one note.
- Every row is ticked; unticked rows are not saved, and they may be left half-edited.
- Rows can be edited before saving; nothing is saved until "Save ticked". If a ticked row is invalid, nothing is saved and the list stays.
- The assistant field accepts up to 1000 characters for this; at most 10 entries per dump.

**A2 acceptance criteria**
- A microphone button appears in `todos.exe` and `assistant.exe` when Whisper is installed and the browser can record; otherwise it is hidden and typing works as before. It does not need an API key.
- Click it, speak, click again to stop: the spoken text appears in the field next to it within seconds; the user then presses Add or Smart add. Nothing is saved automatically.
- Audio is transcribed locally (faster-whisper); it never leaves the laptop. Language is detected automatically (Hungarian and English).
- Clear messages for: microphone blocked, no speech heard, recording too long, model not downloadable. Recording stops by itself after 60 seconds.
- `python src/manage.py download_whisper` downloads the model in advance so the first use is fast.
