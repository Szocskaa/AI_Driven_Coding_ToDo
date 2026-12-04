# Design: retro computer desktop

The app looks like an old computer desktop with three program windows: `todos.exe`, `assistant.exe` and `notes.txt`. All styles are in `src/entries/static/entries/style.css`. Reuse its colours and classes on new pages.

## Colours

| Name in CSS | Colour | Used for |
|---|---|---|
| `--lilac` | `#c9b6ff` | Desktop background (with white dots) |
| `--grey` | `#c0c0c0` | Todos window, buttons, taskbar |
| `--pink` | `#ff5fa2` | Title bar of `todos.exe` |
| `--purple` | `#7c3aed` | Title bar of `assistant.exe` |
| `--blue` | `#2563eb` | Title bar of `notes.txt` |
| `--cream` | `#fffbe0` | Notes window, like a notepad |
| `--yellow` | `#fde047` | Due labels, Smart add button |
| `--green` | `#86efac` | Archive folder |
| `--green-light`, `--green-dark` | `#bbf7d0`, `#14532d` | DONE label |
| `--paper-line` | `#b8ad7a` | Border of the note cards |
| `--green-bar` | `#16a34a` | Title bar of `archive.exe` |
| `--night` | `#1b1440` | Desktop background at night |
| `--navy` | `#000080` | Progress blocks, checked boxes, title bar of `settings.exe` |
| `--white` | `#ffffff` | Boxes and fields, light edge of borders |
| `--shadow` | `#404040` | Dark edge of borders, title bar of `trash.exe` |
| `--text-icon` | `#1a1033` | Names of the desktop icons |
| `--text-done` | `#555555` | Done todos, placeholders |
| `--red` | `#b91c1c` | Delete buttons in the trash |
| `--red-bright` | `#dc2626` | Title bar of `calendar.exe`, calendar icon, number on the trash |
| `--error` | `#a00000` | Errors and overdue todos |

## Fonts

- **Pixelify Sans:** titles, buttons, taskbar buttons and the "DONE" label.
- **IBM Plex Mono:** everything else, including all numbers (in the pixel font, 50% looks like 80%).

Both are stored in `src/entries/static/entries/fonts/` with their licences, so the app works offline.

## Borders

- **Raised** (`--raised`): white on top/left, dark on bottom/right. For windows and things you can press.
- **Sunken** (`--sunken`): the other way round. For fields, the todo list, the progress bar and the active taskbar button.

## Layout

- **From 900px wide:** desktop icons on the left, then `todos.exe`, then `assistant.exe` above `notes.txt`. The windows share the full width and do not cover each other until you drag them.
- **Narrower:** windows below each other, no icons.
- **Taskbar:** always at the bottom. `todos.exe`, `assistant.exe` and `notes.txt` go to their window. "Start" opens a small menu with your name, "Archive", "Calendar", "Settings", "Trash" and "Log out" (a `<details>` element, no JavaScript). Every desktop icon opens a window. The small title bar buttons are decoration, except the x in the windows that open with an icon.

## Moving windows

`src/entries/static/entries/windows.js` (no library) lets you drag a window by its title bar, from 900px wide. The browser remembers the positions. Double click on a title bar puts the window back. Without JavaScript the windows just stay in place.

## Icons

The snowman (`snowman.html`), gear and trash can are small pixel SVGs; the folders and the calendar are only CSS. The microphone (`mic_button.html`) is a normal line icon on purpose. The red circle on the trash shows how many entries are in it.

## Archive, calendar, settings and trash windows

`archive.exe`, `calendar.exe`, `settings.exe` and `trash.exe` are pages of their own, like `edit.exe`. In `settings.exe`, a `<fieldset class="group">` draws the line around each group.

In the trash: up to 600px wide, every table row becomes a small block: the name on top, the rest below.

## Night

With the night setting, `<body>` gets the class `night`. The background becomes dark blue with the same dots as by day, only softer. The names of the icons become white.

## Progress bar

- 20 blocks = 100%. Each block is 14px wide with a 2px gap (narrower on small phones).
- The view `home` counts the todos; the template draws the blocks. No JavaScript.
- Notes and archived todos don't count. The number is rounded down, so the bar is only full when every todo is done.

## New pages

Start with `{% extends "base.html" %}`: the desktop, messages and taskbar are already there. Put a `<section class="window">` with a `.titlebar` and a `.window__content` in the `content` block (copy one from `home.html`, or from `edit.html` for a page with a single window: `.window--dialog`). Use `.btn` for buttons.
