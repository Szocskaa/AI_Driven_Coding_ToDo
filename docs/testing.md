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
| Delete asks first and only deletes with POST | `test_edit_and_delete.py` | pass |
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

## Known bugs

None known.
