// A2 voice input: record with the microphone, let the server (local Whisper) turn the
// recording into text, and put the text into the field next to the button. Nothing is
// saved here: the user checks the text and then presses Add or Smart add.
// Without this file (or in a browser that cannot record) the microphone buttons stay hidden.

const MAX_SECONDS = 60; // stop automatically after one minute

const micButtons = document.querySelectorAll(".btn--mic"); // todos.exe and assistant.exe
const canRecord =
  navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder;

// Only one recording at a time: the button in use, and the status line of its form.
let button = null;
let statusLine = null;

let recorder = null;
let chunks = [];
let timer = null;
let seconds = 0;

function showStatus(text, isError = false) {
  statusLine.textContent = text;
  statusLine.classList.toggle("is-error", isError);
}

function setButton(state) {
  // state: "idle", "recording" or "busy"
  const label = state === "recording" ? "Stop recording" : "Voice input";
  button.classList.toggle("is-recording", state === "recording"); // the CSS swaps the icon
  button.title = label;
  button.setAttribute("aria-label", label);
  for (const micButton of micButtons) {
    // While one button records, the other one has to wait.
    micButton.disabled = state === "busy" || (state === "recording" && micButton !== button);
  }
}

async function startRecording() {
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    showStatus("Microphone blocked. Allow it in the browser (icon in the address bar).", true);
    return;
  }

  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.addEventListener("dataavailable", (event) => chunks.push(event.data));
  recorder.addEventListener("stop", () => {
    stream.getTracks().forEach((track) => track.stop()); // turn the microphone off
    sendRecording(new Blob(chunks, { type: recorder.mimeType }));
  });
  recorder.start();

  seconds = 0;
  setButton("recording");
  showStatus("Recording… 0 s. Press the button again to stop.");
  timer = setInterval(() => {
    seconds += 1;
    showStatus(`Recording… ${seconds} s. Press the button again to stop.`);
    if (seconds >= MAX_SECONDS) stopRecording();
  }, 1000);
}

function stopRecording() {
  clearInterval(timer);
  if (recorder && recorder.state === "recording") recorder.stop();
}

async function sendRecording(blob) {
  setButton("busy");
  showStatus("Transcribing… (the very first time this can take a few minutes: the speech model downloads once)");

  const form = button.closest("form");
  const data = new FormData();
  data.append("audio", blob, "recording.webm");

  try {
    const response = await fetch(button.dataset.voiceUrl, {
      method: "POST",
      body: data,
      headers: { "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value },
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Something went wrong.");

    const field = document.getElementById(button.dataset.voiceTarget);
    field.value = field.value.trim() ? `${field.value.trim()} ${result.text}` : result.text;
    field.focus();
    showStatus("Done. Check the text before you add it.");
  } catch (error) {
    showStatus(error.message || "Could not reach the app. Is the server running?", true);
  } finally {
    setButton("idle");
  }
}

if (canRecord) {
  for (const micButton of micButtons) {
    micButton.hidden = false;
    micButton.addEventListener("click", () => {
      if (recorder && recorder.state === "recording") {
        stopRecording();
        return;
      }
      button = micButton;
      statusLine = button.closest("form").querySelector(".voice-status");
      startRecording();
    });
  }
}
