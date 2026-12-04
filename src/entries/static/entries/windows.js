// Lets you drag the windows by their title bar, like on an old desktop.
// The app also works without this file: the windows then stay where the CSS puts them.

const STORAGE_KEY = "retro-desktop";
const desktop = document.querySelector(".desktop");
const windows = document.querySelectorAll(".window");
const bigScreen = window.matchMedia("(min-width: 900px)"); // same width as in style.css

// The page reloads after every add or check, so the browser remembers the
// layout: { active: "todos-window", positions: { "todos-window": { x, y } } }
let layout = { active: null, positions: {} };
try {
  layout = JSON.parse(localStorage.getItem(STORAGE_KEY)) || layout;
} catch {
  // Nothing usable was saved: keep the default layout.
}

function saveLayout() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(layout));
  } catch {
    // The browser does not allow saving: dragging still works until the next reload.
  }
}

// Move a window x and y pixels away from its normal place.
function moveWindow(win, x, y) {
  // Keep the title bar on the desktop, so a window can never get lost.
  const titlebar = win.querySelector(".titlebar");
  const minX = -win.offsetLeft;
  const maxX = desktop.clientWidth - win.offsetWidth - win.offsetLeft;
  const minY = -win.offsetTop;
  const maxY = desktop.clientHeight - titlebar.offsetHeight - win.offsetTop;
  x = Math.max(minX, Math.min(x, maxX));
  y = Math.max(minY, Math.min(y, maxY));

  win.style.setProperty("--move-x", x + "px");
  win.style.setProperty("--move-y", y + "px");
  return { x, y };
}

// Put a window in front and press its button in the taskbar.
function activateWindow(id) {
  for (const win of windows) {
    win.classList.toggle("is-active", win.id === id);
  }
  for (const button of document.querySelectorAll("a.taskbar__button")) {
    button.classList.toggle("is-active", button.hash === "#" + id);
  }
  layout.active = id;
  saveLayout();
}

function restorePositions() {
  if (!bigScreen.matches) return; // on phones the windows are below each other
  for (const win of windows) {
    const position = layout.positions[win.id];
    if (position) moveWindow(win, position.x, position.y);
  }
}

for (const win of windows) {
  const titlebar = win.querySelector(".titlebar");
  let dragStart = null; // where the mouse and the window were when dragging began

  win.addEventListener("pointerdown", () => activateWindow(win.id));

  titlebar.addEventListener("pointerdown", (event) => {
    if (!bigScreen.matches || event.button !== 0) return; // left mouse button only
    if (event.target.closest("a")) return; // in some windows the x is a link, not a handle
    const saved = layout.positions[win.id] || { x: 0, y: 0 };
    const position = moveWindow(win, saved.x, saved.y); // where it really is now
    dragStart = { x: event.clientX - position.x, y: event.clientY - position.y };
    titlebar.setPointerCapture(event.pointerId); // keep following a fast mouse
  });

  titlebar.addEventListener("pointermove", (event) => {
    if (!dragStart) return;
    layout.positions[win.id] = moveWindow(
      win,
      event.clientX - dragStart.x,
      event.clientY - dragStart.y
    );
  });

  // Runs when the drag ends, whatever the reason.
  titlebar.addEventListener("lostpointercapture", () => {
    dragStart = null;
    saveLayout();
  });

  // Double click: back to the normal place.
  titlebar.addEventListener("dblclick", () => {
    if (!bigScreen.matches) return;
    delete layout.positions[win.id];
    moveWindow(win, 0, 0);
    saveLayout();
  });
}

for (const button of document.querySelectorAll("a.taskbar__button")) {
  button.addEventListener("click", () => activateWindow(button.hash.slice(1)));
}

window.addEventListener("resize", restorePositions);
restorePositions();
// The saved window may be on another page (edit.exe is not on the start page).
if (document.getElementById(layout.active)) activateWindow(layout.active);
