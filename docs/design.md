# Design: retro 90s computer

The app looks like a program window on an old computer. All styles are in one file: `src/entries/static/entries/style.css`. Reuse its colours and classes on new pages.

## Colours

| Name in CSS | Colour | Used for |
|---|---|---|
| `--teal` | `#008b8b` | Page background |
| `--grey` | `#c0c0c0` | Window and buttons |
| `--navy` | `#000080` | Title bar, progress blocks, check marks |
| `--white` | `#ffffff` | Boxes and fields, light edge of borders |
| `--shadow` | `#404040` | Dark edge of borders |
| `--text-done` | `#555555` | Done todos, placeholders |
| `--error` | `#a00000` | Errors and overdue todos |

## Fonts

- **Pixelify Sans:** titles, buttons and the "DONE" label.
- **IBM Plex Mono:** everything else, including the percentage (in the pixel font, 50% looks like 80%).

Both are stored in `src/entries/static/entries/fonts/` with their licences, so the app works offline.

## Borders

- **Raised** (`--raised`): white on top/left, dark on bottom/right. For things you can press, and the window.
- **Sunken** (`--sunken`): the other way round. For fields, the list and the progress bar.

## Progress bar

- 20 blocks = 100%. Each block is 14px wide with a 2px gap (narrower on very small phones).
- The view `home` counts the todos; the template draws the blocks. No JavaScript.
- Notes don't count. The number is rounded down, so the bar is only full when every todo is done.

## New pages

Start with `{% extends "base.html" %}`: the window, title bar and messages are already there. Use `.btn` for buttons. The other class names are listed in `docs/prd.md`.
