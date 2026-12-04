// A2 voice input: record with the microphone, let the server (local Whisper) turn the
// recording into text, and put the text into the add field. Nothing is saved here:
// the user checks the text and then presses Add or ✨ Smart add.
// Without this file (or in a browser that cannot record) the 🎤 button stays hidden.

const MAX_SECONDS = 60; // stop automatically after one minute

const button = document.querySelector(".btn--mic");
const statusLine = document.querySelector(".voice-status");
const canRecord =
  button && navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder;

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
  button.classList.toggle("is-recording", state === "recording");
  button.disabled = state === "busy";
  button.textContent = state === "recording" ? "■ Stop" : "🎤";
  button.title = state === "recording" ? "Stop recording" : "Speak instead of typing";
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
  showStatus("Recording… 0 s. Press ■ Stop when you are done.");
  timer = setInterval(() => {
    seconds += 1;
    showStatus(`Recording… ${seconds} s. Press ■ Stop when you are done.`);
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
    showStatus("Done. Check the text, then press Add or ✨ Smart add.");
  } catch (error) {
    showStatus(error.message || "Could not reach the app. Is the server running?", true);
  } finally {
    setButton("idle");
  }
}

if (canRecord) {
  button.hidden = false;
  button.addEventListener("click", () => {
    if (recorder && recorder.state === "recording") stopRecording();
    else startRecording();
  });
}
