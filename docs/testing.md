# Testing

Run the automated tests from the repo root with `pytest`.

## Acceptance checklist

**S2 Look and feel** (checked 2026-12-03)

| Criterion | How it was checked | Result |
|---|---|---|
| Every page extends `base.html` with header, content and messages | `test_smoke.py`, `test_add_and_list.py` | pass |
| One local CSS file, nothing loaded from the internet | `test_progress_and_done.py` | pass |
| Usable at 375 px and on a laptop | Screenshots in Chrome at 375 and 1200 px; no sideways scrolling | pass |
| Empty list shows a friendly message | `test_add_and_list.py` | pass |
| Colours and fonts written down | `docs/design.md` | pass |
| Progress bar shows the percentage of done todos | `test_progress_and_done.py` | pass |
| Todos can be marked done and undone, POST only | `test_progress_and_done.py` | pass |
| Done todos are struck through, grey and labelled "DONE" | `test_progress_and_done.py` (label), screenshot (look) | pass |

## Known bugs

None known.
