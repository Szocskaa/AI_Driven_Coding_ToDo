# Testing

Run the automated tests from the repo root with `pytest`.

## Acceptance checklist

**S2 Look and feel** (checked 2026-12-03)

| Criterion | How it was checked | Result |
|---|---|---|
| Every page extends `base.html` with desktop, messages and taskbar | `test_smoke.py`, `test_add_and_list.py`, `test_windows.py` | pass |
| Todos and notes have separate windows, each with its own form and list | `test_windows.py` | pass |
| Windows can be dragged, keep their place after a reload, cannot leave the desktop, and go back on double click | Automated browser script in Chrome, 1200 px (not part of `pytest`) | pass |
| App still works with JavaScript turned off | Added a note in Chrome without JavaScript | pass |
| One local CSS file (and one JS file), nothing loaded from the internet | `test_progress_and_done.py` | pass |
| Usable at 375 px and on a laptop | Screenshots in Chrome at 375, 900 and 1200 px; no sideways scrolling | pass |
| Empty list shows a friendly message | `test_add_and_list.py` | pass |
| Colours and fonts written down | `docs/design.md` | pass |
| Progress bar shows the percentage of done todos | `test_progress_and_done.py` | pass |
| Todos can be marked done and undone, POST only | `test_progress_and_done.py` | pass |
| Done todos are struck through, grey and labelled "DONE" | `test_progress_and_done.py` (label), screenshot (look) | pass |

**S4 Filter** (checked 2026-12-03)

| Criterion | How it was checked | Result |
|---|---|---|
| All / Open / Done show the right todos | `test_filter.py` | pass |
| The choice is in the URL and stays after a reload | `test_filter.py`, reload in Chrome | pass |
| The filter stays after adding or marking a todo | `test_filter.py` | pass |
| Progress bar counts all todos, whatever the filter | `test_filter.py` | pass |
| Usable at 375 px and on a laptop | Screenshots in Chrome at 375 and 1200 px | pass |

**S5 Edit and delete** (checked 2026-12-03)

| Criterion | How it was checked | Result |
|---|---|---|
| Edit page opens with the current values | `test_edit_and_delete.py` | pass |
| Saving updates the entry; an empty title is refused | `test_edit_and_delete.py` | pass |
| Delete asks first and only deletes with POST (since S9: moves to the trash) | `test_edit_and_delete.py` | pass |
| The filter stays after editing or deleting | `test_edit_and_delete.py` | pass |
| Usable at 375 px and on a laptop | Screenshots in Chrome at 375 and 1200 px | pass |

**S7 User accounts** (checked 2026-12-04)

| Criterion | How it was checked | Result |
|---|---|---|
| Sign up, log in and log out work; mistakes show an error | `test_accounts.py`, Chrome | pass |
| Simple passwords such as "123" are allowed | `test_accounts.py` | pass |
| Pages look like the rest of the app | Screenshots in Chrome: log in, sign up and Start menu at 1200 px, Start menu at 375 px | pass |
| Logged-out visitors are sent to the login page | `test_accounts.py` | pass |
| Users only see and change their own entries; others give 404 | `test_accounts.py` | pass |
| Entries saved from the AI suggestions also get an owner | `test_accounts.py` | pass |
| Entries from before accounts go to the first person who signs up | `test_accounts.py`, and on a copy of a real database | pass |

**S8 Final design** (checked 2026-12-04)

| Criterion | How it was checked | Result |
|---|---|---|
| Smart add is only in `assistant.exe`; without a key the snowman sleeps and shows no form | `test_windows.py`, Chrome | pass |
| AI suggestions and errors appear, and nothing is saved before confirming | `test_ai_quick_add.py`, `test_ai_brain_dump.py`, Chrome with a fake AI | pass |
| Both microphone buttons put the text in their own field; only one records at a time | `test_voice_input.py`, Chrome with a simulated microphone and fake Whisper | pass |
| Due labels: yellow, red when overdue, year only if it is not this year | `test_notes_and_due_dates.py`, screenshots | pass |
| Three windows can be dragged and keep their place | `assistant.exe` dragged in Chrome | pass |
| No sideways scrolling from 320 to 1280 px | Chrome at 320, 375, 899, 900, 1000 px; screenshots at 375, 900 and 1280 px | pass |

**S9 Trash** (checked 2026-12-04)

| Criterion | How it was checked | Result |
|---|---|---|
| Deleted notes and todos leave their window, are still in the database and appear in the trash | `test_trash.py` | pass |
| They do not count as progress and cannot be edited or marked | `test_trash.py` | pass |
| Restore puts the entry back with its text, due date and done state | `test_trash.py`, Chrome | pass |
| Delete and "Empty trash" ask first, and never touch entries outside the trash | `test_trash.py`, Chrome | pass |
| After 30 days an entry is deleted forever; after 29 days it is still there | `test_trash.py` | pass |
| The red circle shows the number of entries | `test_trash.py`, Chrome | pass |
| Other people's trash is private; visitors go to the login page | `test_trash.py`, `test_accounts.py` | pass |
| Usable on phones and laptops, no sideways scrolling | Chrome from 320 to 1280 px, screenshots | pass |

How the tests work: nobody waits 30 days. The helper `create_deleted` makes an entry whose `deleted_at` is already 29 or 30 days in the past. The test then opens the page and checks which entries are left in the database.

**S10 Archive and settings** (checked 2026-12-04)

| Criterion | How it was checked | Result |
|---|---|---|
| The date is saved when a todo is marked as done, removed when it is open again, and kept when it is edited | `test_archive_and_settings.py` | pass |
| Old done todos get a date in the migration | `test_archive_and_settings.py`, and by migrating an older demo database | pass |
| After 2 days a done todo is still in `todos.exe`; after 3 days it is in the archive | `test_archive_and_settings.py`, Chrome | pass |
| Open todos, notes and deleted todos are never in the archive | `test_archive_and_settings.py` | pass |
| "auto-archives in N days" is correct and hidden with "never" | `test_archive_and_settings.py`, Chrome | pass |
| Reopen brings a todo back | `test_archive_and_settings.py`, Chrome | pass |
| Settings are saved and used: 7 days, never, trash after 7 days, night | `test_archive_and_settings.py`, Chrome | pass |
| Cancel saves nothing | Chrome | pass |
| Archive and settings are private; visitors go to the login page | `test_archive_and_settings.py`, `test_accounts.py` | pass |
| Usable on phones and laptops, no sideways scrolling | Chrome from 320 to 900 px; screenshots at 375 and 1280 px | pass |

How the tests work: like in S9, nobody waits. The helper `create_done` makes a todo that was done some days ago, and `save_settings` presses OK in the settings window. The test then opens the pages and checks where the todo is shown.

**S11 Calendar** (checked 2026-12-04)

| Criterion | How it was checked | Result |
|---|---|---|
| Todos are grouped by day and sorted by time; the year only shows if it is not this year | `test_calendar.py`, Chrome | pass |
| Overdue todos are together at the top, with their date | `test_calendar.py`, Chrome | pass |
| Done and deleted todos, todos without a date and notes are not shown | `test_calendar.py` | pass |
| A click on a todo opens its edit page | `test_calendar.py`, Chrome | pass |
| Other people's todos are private; visitors go to the login page | `test_calendar.py`, `test_accounts.py` | pass |
| Usable on phones and laptops, no sideways scrolling | Chrome from 320 to 1366 px; screenshots at 375 and 1366 px | pass |

How the tests work: `fixed_now` makes the app believe it is always Friday 4 December 2026, 12:00. So "today" and "tomorrow" are the same whenever the tests run.

## Known bugs

None known.
