"use strict";
const el = id => document.getElementById(id);
const form = el("questions"), question = el("question");
const mic = el("mic"), speak = el("speak"), synth = window.speechSynthesis;
let canDictate = false;
let recording, playback, request, conversation;

function statusMessage(text, error = false) {
  el("status").textContent = text;
  el("status").classList.toggle("error", error);
}

function controls() {
  mic.disabled = !canDictate || !!request;
  el("ask").disabled = !!recording || !!request;
  question.readOnly = !!recording || !!request;
  speak.disabled = !!recording;
}

function voiceMessage(text, error = false) {
  el("voice").textContent = text;
  el("voice").classList.toggle("error", error);
}

function resetVoice() {
  voiceMessage(canDictate ? "English dictation is processed on this computer. Review before sending." :
    "Dictation unavailable in this browser. Type your question.");
  controls();
}

function finishRecording(message, error = false) {
  recording = null;
  mic.querySelector("b").textContent = "Dictate";
  controls();
  voiceMessage(message, error);
}

mic.onclick = async () => {
  if (recording) return recording.stop();
  if (!binding || !canDictate || request) return;
  stopPlayback();
  const original = question.value;
  const controller = new AbortController();
  let stream, context, recorder, timer, stopping = false, size = 0;
  const chunks = [];
  function release() {
    clearTimeout(timer);
    stream?.getTracks().forEach(track => track.stop());
    recorder?.disconnect();
    if (context && context.state !== "closed") context.close().catch(() => {});
  }
  const capture = {
    abort() {
      controller.abort();
      release();
      chunks.length = 0;
    },
    async stop() {
      if (stopping) return;
      stopping = true;
      release();
      if (!recorder || size < 3200) return finishRecording("No audio captured. Try again.", true);
      mic.disabled = true;
      voiceMessage("Transcribing on this computer…");
      const timeout = setTimeout(() => controller.abort(), 60000);
      try {
        const response = await fetch("/dictate", {
          method: "POST", mode: "same-origin", redirect: "error", cache: "no-store",
          headers: {"Content-Type": "application/octet-stream", "X-Desk-Session": binding},
          body: new Blob(chunks), signal: controller.signal
        });
        if (recording !== capture) return;
        if (response.status === 401) return lockDesk("Session expired. Sign in again.");
        if (!response.ok) throw new Error();
        const data = await response.json();
        if (recording !== capture) return;
        if (!data.text) return finishRecording("No speech detected. Try again or type.", true);
        question.value = [original, data.text].filter(Boolean).join(" ");
        finishRecording("Transcript added. Check names and numbers before sending.");
        question.focus();
      } catch {
        if (recording === capture) finishRecording("Local transcription unavailable. Type your question.", true);
      } finally {
        clearTimeout(timeout);
        chunks.length = 0;
      }
    }
  };
  recording = capture;
  controls();
  mic.querySelector("b").textContent = "Stop";
  voiceMessage("Waiting for microphone access…");
  try {
    context = new AudioContext({sampleRate: 16000});
    if (context.sampleRate !== 16000) throw new Error();
    await context.audioWorklet.addModule("/static/recorder.js");
    if (recording !== capture) return release();
    stream = await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1}, video: false});
    if (recording !== capture) return release();
    await context.resume();
    if (recording !== capture) return release();
    recorder = new AudioWorkletNode(context, "desk-recorder");
    recorder.port.onmessage = ({data}) => {
      if (recording !== capture || stopping) return;
      if (size + data.byteLength > 640000) return capture.stop();
      chunks.push(data);
      size += data.byteLength;
    };
    context.createMediaStreamSource(stream).connect(recorder).connect(context.destination);
    voiceMessage("Listening locally. Stop when finished (20 seconds maximum).");
    timer = setTimeout(capture.stop, 20000);
  } catch {
    release();
    if (recording === capture) finishRecording("Cannot start local dictation. Type your question.", true);
  }
};

function stopPlayback() {
  if (playback) {
    playback = null;
    synth.cancel();
  }
  speak.textContent = "Read aloud";
  el("audio").textContent = "";
}

speak.onclick = () => {
  if (playback) return stopPlayback();
  try {
    const voices = synth.getVoices().filter(v => v.localService === true && /^en/i.test(v.lang));
    const voice = voices.find(v => v.lang === "en-IN") || voices[0];
    if (!voice) throw new Error();
    const utterance = new SpeechSynthesisUtterance(el("answer").textContent);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.onend = () => {
      if (playback === utterance) stopPlayback();
    };
    utterance.onerror = () => {
      if (playback !== utterance) return;
      stopPlayback();
      el("audio").textContent = "Playback failed. Try again.";
    };
    playback = utterance;
    speak.textContent = "Stop reading";
    el("audio").textContent = "Reading on device…";
    synth.speak(utterance);
  } catch {
    stopPlayback();
    el("audio").textContent = "Playback requires an available on-device English voice.";
  }
};

function clearReply() {
  stopPlayback();
  el("answer").textContent = "";
  el("sources").replaceChildren();
  el("reply").hidden = true;
}

function resetSession() {
  request?.abort();
  request = null;
  const previous = recording;
  finishRecording("");
  previous?.abort();
  question.value = "";
  conversation = null;
  clearReply();
  resetVoice();
  el("empty").hidden = false;
  statusMessage("Ready for a question");
}

let binding, expiry;
const signin = el("signin");
function lockDesk(message = "") {
  clearTimeout(expiry);
  canDictate = false;
  binding = null;
  resetSession();
  el("desk").hidden = true;
  el("identity").textContent = "";
  signin.reset();
  signin.hidden = false;
  el("loginStatus").textContent = message;
}
function openDesk(profile) {
  canDictate = profile.dictation === true && ["127.0.0.1", "localhost", "[::1]"].includes(location.hostname)
    && !!navigator.mediaDevices?.getUserMedia && !!window.AudioWorkletNode;
  clearTimeout(expiry);
  resetSession();
  binding = profile.binding;
  signin.reset();
  signin.hidden = true;
  el("identity").textContent = "Signed in · " + profile.role.replaceAll("_", " ");
  el("desk").hidden = false;
  expiry = setTimeout(() => lockDesk("Session expired. Sign in again."), profile.seconds * 1000);
  question.focus();
}
signin.onsubmit = async event => {
  event.preventDefault();
  el("loginButton").disabled = true;
  try {
    const response = await fetch("/login", {
      method: "POST", mode: "same-origin", redirect: "error",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({name: el("alias").value.trim(), password: el("password").value})
    });
    if (!response.ok) throw new Error();
    openDesk(await response.json());
  } catch {
    lockDesk("Sign-in failed. Check your demo account or contact the organiser.");
  } finally {
    el("loginButton").disabled = false;
  }
};
el("clear").onclick = () => { resetSession(); question.focus(); };
el("logout").onclick = async () => {
  resetSession();
  try {
    const response = await fetch("/logout", {method: "POST", mode: "same-origin", redirect: "error",
      headers: {"Content-Type": "application/json", "X-Desk-Session": binding}, body: "{}"});
    if (!response.ok && response.status !== 401) throw new Error();
    lockDesk("Signed out.");
  } catch {
    lockDesk("Could not confirm sign-out. Clear site cookies before leaving this device.");
  }
};
window.addEventListener("pagehide", () => lockDesk());
window.addEventListener("pageshow", async () => {
  try {
    const response = await fetch("/session", {mode: "same-origin", cache: "no-store"});
    if (response.ok) openDesk(await response.json());
    else lockDesk();
  } catch { lockDesk("Cannot reach the desk."); }
});
question.onkeydown = event => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    form.requestSubmit();
  }
};

form.onsubmit = async event => {
  event.preventDefault();
  if (recording || request) return;
  if (!binding || !question.value.trim()) {
    statusMessage("Enter a question.", true);
    question.focus();
    return;
  }
  clearReply();
  el("empty").hidden = true;
  const controller = new AbortController();
  request = controller;
  controls();
  statusMessage("Checking claims and policy records…");
  const timer = setTimeout(() => controller.abort(), 60000);
  try {
    conversation ||= crypto.randomUUID();
    const response = await fetch("/ask", {
      method: "POST", mode: "same-origin", redirect: "error", cache: "no-store",
      headers: {"Content-Type": "application/json", "X-Desk-Session": binding},
      body: JSON.stringify({question: question.value.trim(),
        conversation_id: conversation}),
      signal: controller.signal
    });
    if (controller !== request) return;
    if (response.status === 401) return lockDesk("Session changed or expired. Sign in again.");
    if (!response.ok) throw new Error();
    const data = await response.json();
    if (controller !== request) return;
    if (typeof data.answer !== "string" || !data.answer.trim() ||
        typeof data.refused !== "boolean" || !Array.isArray(data.sources) ||
        !data.sources.every(source => typeof source === "string")) throw new Error();
    el("answer").textContent = data.answer;
    for (const source of data.sources) {
      const item = document.createElement("li");
      item.textContent = source;
      el("sources").append(item);
    }
    if (!data.sources.length) el("sources").textContent = "No sources provided.";
    el("reply").hidden = false;
    statusMessage(data.refused ? "Request declined" : data.value === "not_found" ?
      "Information not found" : "Answer ready");
    el("status").scrollIntoView({block: "nearest"});
  } catch {
    if (controller === request) {
      statusMessage(controller.signal.aborted ? "Request timed out. Try again." :
        "Could not retrieve an answer. Check your details and connection, then retry.", true);
    }
  } finally {
    clearTimeout(timer);
    if (controller === request) {
      request = null;
      controls();
    }
  }
};
resetVoice();
