# Lean PRD: how the finished app works

This describes the **end product** (MVP + Sprint 2), so design and code aim at the same target. What is built when is in `docs/stories.md`; why, in `docs/decisions.md`.

**Not built (2026-12-04):** tags (F10), automatic tags (A5) and "What should I do now?" (A8, section 6). Where this document mentions them, it describes a next version.

## Product in one sentence
A personal, local web app where you and your friends each keep **notes** and **todos**, and where AI turns quick, messy input (typed or spoken) into tidy entries that **you confirm** before they are saved.

## Users and principles
- **Users:** Áron, Flors and friends, each with their own account on the same local app. Laptop first, should also work at phone width.
- **Fast capture:** adding something takes one field and Enter. Details are optional.
- **AI proposes, user decides:** AI never saves on its own; it fills in a proposal the user can edit, accept or discard.
- **Works without AI:** with no API key, all AI controls are hidden and nothing looks broken.
- **Calm and clear:** few colours, lots of whitespace, status visible at a glance (open / done / overdue).

## Screens

### 1. Log in / Sign up (S7)
Username + password; link between the two. Errors shown inline. After login → Home.

### 2. Home: the main screen (S3, S4, S6, later AI)
A retro desktop with three windows and a taskbar (look: `docs/design.md`). Side by side on big screens, where they can be dragged; below each other on phones.

1. **Window `todos.exe`,** top to bottom:
   - Title, "X of Y done" and the **progress bar** (percentage of todos done).
   - **Add form:** one text field + Add button. Enter submits. "More" reveals optional **due date and time** and **details**.
   - A **microphone** button (A2).
   - **Filter bar:** All · Open · Done (S4); *Sprint 2:* tag chips (F10).
   - **Todo list,** newest first: checkbox to mark done, title, due date if set, details, tags, edit and delete actions.
   - **States:** *open* (normal), *done* (struck through, grey, "DONE" label), *overdue* (open todo past its due date: red label).
2. **Window `assistant.exe`:** a snowman, a text field, **Smart add** (A1/A3) and a microphone (A2). The AI proposals appear here. Without an API key the snowman sleeps and there are no controls.
3. **Window `notes.txt`:**
   - **Add form:** title, optional text, Save button.
   - **Note list,** newest first: title in bold, text, tags, edit and delete actions; **no** done control.
4. **Empty state** in each window: friendly message + hint to add the first entry.
5. **Messages:** short success/error banners ("Entry added", "Entry moved to the trash").
6. **Taskbar:** a button for each window and "X/Y done". The Start menu shows the logged-in user, "Archive" and "Settings" (S10), "Calendar" (S11), "Trash" (S9) and "Log out" (S7).

### 3. Edit entry (S5)
Same fields as capture, prefilled. Save / Cancel. **Delete** asks for confirmation on a separate confirm view (S5) and moves the entry to the trash (S9).

### 3b. Trash (S9)
The trash icon opens `trash.exe`: deleted entries with name, type, date and days left. **Restore** puts an entry back; **Delete** and **Empty trash** delete forever, after a confirmation. After 30 days (or 7, see settings) entries are deleted automatically.

### 3c. Archive (S10)
Todos that were done 3 days ago or earlier (or 7, see settings) move from `todos.exe` to `archive.exe`: DONE label, name, date. **Reopen** brings a todo back. Until then, done todos show "auto-archives in N days".

### 3d. Settings (S10)
`settings.exe`, for each user: archive after 3 days, 7 days or never; empty the trash after 30 or 7 days; day or night desktop. **Cancel** · **OK**.

### 3e. Calendar (S11)
`calendar.exe` lists the open todos with a due date, day by day: OVERDUE, TODAY, TOMORROW, then the dates. A click on a todo opens its edit page.

### 4. AI proposal card (Sprint 2: A1, A3, A5)
After Smart add or voice input, a card appears in **`assistant.exe`** instead of saving:
- **A1 quick add:** one proposed entry with title, kind, due date/time and tags, all editable. Buttons: **Save** · **Discard**.
- **A3 brain dump:** a list of several proposed todos, each with a checkbox (all ticked) and editable fields. Buttons: **Save selected** · **Discard**.
- While the AI works: a loading state ("Thinking…"); on error: a message and the original text kept, so nothing is lost.

### 5. Voice input (Sprint 2: A2)
Microphone button states: **idle** → **recording** (pulsing, with a timer and Stop) → **transcribing** ("Transcribing…") → transcript goes into the capture field / proposal card. First use may take longer (model download): say so.

### 6. "What should I do now?" (Sprint 2: A8)
A button on Home → small dialog: "How much time do you have?" (15 min / 30 min / 1 h / custom) → the AI picks one open todo and explains why in one sentence, with **Start** (just closes) and **Pick another**.

## Not in scope
No hosting or public URL, no Google login, no sharing between users (shared todos is a possible later feature, so leave room for it but don't design it now).

## Design hooks (shared vocabulary for templates and CSS)
Templates use these class names so styles and code stay in sync. Flors may rename them in `docs/design.md`; code follows.

| Class | Used for |
|---|---|
| `.capture`, `.capture__field`, `.capture__more` | Capture bar |
| `.desktop`, `.window`, `.titlebar`, `.window__content` | Desktop and windows |
| `.taskbar`, `.taskbar__button`, `.taskbar__status` | Taskbar |
| `.filters`, `.filters__item`, `.is-active` | Filter bar |
| `.entry-list`, `.entry` | List and items |
| `.entry--todo`, `.entry--note` | Kind |
| `.entry--done`, `.entry--overdue` | State |
| `.entry__title`, `.entry__meta`, `.entry__body`, `.entry__actions` | Parts of an item |
| `.empty-state` | Nothing to show |
| `.messages`, `.message.success`, `.message.error` | Banners |
| `.proposal` | AI proposal card (Sprint 2) |
| `.btn`, `.btn--primary`, `.btn--danger`, `.btn--ghost` | Buttons |
